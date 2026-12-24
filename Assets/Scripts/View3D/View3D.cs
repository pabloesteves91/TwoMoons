using UnityEngine;

namespace TwoMoons
{
    /// <summary>
    /// 3D-Ansicht eines Spielobjekts. Die Logik arbeitet weiter mit dem SpriteRenderer (Bild, Farbe, sichtbar, Blickrichtung);
    /// diese Komponente liest ihn jedes Frame und zeigt stattdessen das passende Modell.
    /// Gibt es kein Modell, liegt das Bild flach auf dem Boden (Teppich, Fleck) oder schwebt als Symbol über dem Objekt.
    /// </summary>
    public class View3D : MonoBehaviour
    {
        /// <summary>Höhe, in der Wand-Deko hängt.</summary>
        const float WallHeight = 1.42f;
        const float TurnSpeed = 720f;

        SpriteRenderer source;
        View3D parentView;
        DeliveryBox carriedBox;
        Transform lastParent;

        Transform holder;
        string shownKey;
        Color shownColor = Color.white;
        Renderer[] modelRenderers;
        float top;
        SpriteRenderer icon;
        MaterialPropertyBlock block;

        // Fester Platz im Elternobjekt (Ware im Regal, Karten in der Vitrine, Pokale)
        bool hasSlot;
        Vector3[] slots;
        float slotScale = 1f;
        float slotTilt;
        CardDef card;
        /// <summary>Note der Karte, 0 = nicht bewertet.</summary>
        int grade;
        bool cardChanged;

        // Zufälliges Aussehen für Kunden, bleibt bis zum Verlassen des Ladens gleich
        static int nextVariant;
        int variant;
        string guestKey;
        Customer customer;

        FigureMotion figure;
        Vector2 facing = Vector2.down;
        Vector2 targetFacing = Vector2.down;
        Vector3 lastPosition;
        float stillTime;
        bool lastFlip;
        View3D carried;
        float checkTimer;

        /// <summary>Durchsichtige Bau-Vorschau.</summary>
        public bool Ghost;
        /// <summary>Sprunghöhe (Jubel bei der Siegerehrung).</summary>
        public float Hop;

        public static View3D Of(Component component) => component.GetComponent<View3D>();

        /// <summary>Position in der Höhe <paramref name="height"/> über einem Punkt am Boden.</summary>
        public static Vector3 Above(Vector3 ground, float height) => new Vector3(ground.x, ground.y, -height);

        void Awake()
        {
            source = GetComponent<SpriteRenderer>();
            block = new MaterialPropertyBlock();
            lastPosition = transform.position;
            variant = nextVariant++;
            // Schrittweite 7 ist teilerfremd zu 15: erst nach 15 Kunden wiederholt sich eine Figur.
            guestKey = $"guest{variant * 7 % GuestCount + 1:00}";
        }

        void OnEnable()
        {
            if (holder != null) holder.gameObject.SetActive(true);
        }

        void OnDisable()
        {
            if (holder != null) holder.gameObject.SetActive(false);
        }

        void OnDestroy()
        {
            if (holder != null) Destroy(holder.gameObject);
        }

        /// <summary>
        /// Feste Plätze relativ zum Elternobjekt: x = rechts, y = nach hinten, z = Höhe. Pro Platz ein Modell.
        /// <paramref name="tilt"/> lehnt es nach hinten, damit man die Vorderseite von schräg oben sieht.
        /// </summary>
        public void SetSlots(float scale, float tilt, params Vector3[] places)
        {
            slotTilt = tilt;
            hasSlot = true;
            slots = places;
            slotScale = scale;
            shownKey = null;
        }

        /// <summary>Echtes Kartenbild auf der Karte zeigen (Vitrine).</summary>
        public void SetCard(CardDef value, int newGrade)
        {
            if (card == value && grade == newGrade) return;
            card = value;
            grade = newGrade;
            cardChanged = true;
        }

        /// <summary>Ankerpunkt des Modells: Boden bzw. bei Wand-Deko die Wandmitte.</summary>
        Vector3 Anchor
        {
            get
            {
                var p = transform.position;
                if (IsWallDeco(shownKey)) return new Vector3(p.x, ShopGrid.Height - 1 - 0.06f, -WallHeight);
                if (shownKey == "storageDoor") return new Vector3(ShopGrid.StorageCell.x + 1.04f, p.y, 0f);
                return new Vector3(p.x, p.y, -Hop);
            }
        }

        static bool IsWallDeco(string key)
        {
            switch (key)
            {
                case "poster": case "wallClock": case "fairyLights": case "tournamentBoard": case "tv":
                case "neonSign": case "trophyWall": case "alarm": return true;
                default: return false;
            }
        }

        /// <summary>So viele verschiedene Kunden gibt es (guest01.fbx, guest02.fbx, …).</summary>
        const int GuestCount = 15;

        string KeyOf(Sprite sprite)
        {
            string key = sprite != null ? sprite.name : null;
            if (key == null) return null;
            // Die vordere Wand ist niedrig, damit man in den Laden sieht.
            if (key == "wall" && transform.position.y < 2f) return "wallLow";
            if (key == "slabIcon") return Models3D.SlabKey(grade);
            if (key == "police" && variant % 2 == 1) return "police2";
            if (!key.StartsWith("customer")) return key;
            if (customer != null && customer.IsRobber) return "robber";
            return customer != null && customer.Regular >= 0 ? Regulars.All[customer.Regular].Guest : guestKey;
        }

        void LateUpdate()
        {
            if (transform.parent != lastParent)
            {
                lastParent = transform.parent;
                parentView = lastParent != null ? lastParent.GetComponent<View3D>() : null;
                carriedBox = GetComponent<DeliveryBox>();
                customer = GetComponent<Customer>();
            }

            string key = KeyOf(source.sprite);
            bool isIcon = parentView != null && !hasSlot && carriedBox == null;
            if (isIcon)
            {
                ShowIcon();
                return;
            }

            if (key != shownKey || cardChanged) Rebuild(key);
            // Ohne Modell zeigt der SpriteRenderer das Bild flach auf dem Boden.
            source.forceRenderingOff = holder != null;
            if (holder == null) return;

            if (holder.gameObject.activeSelf != source.enabled) holder.gameObject.SetActive(source.enabled);
            if (source.color != shownColor) Tint(source.color);
            if (hasSlot) PlaceInParent();
            else if (parentView != null) PlaceCarried();
            else if (figure != null) PlacePerson();
            else PlaceObject();
            lastPosition = transform.position;
        }

        // ---------- Modell ----------

        void Rebuild(string key)
        {
            if (holder != null) Destroy(holder.gameObject);
            holder = null;
            figure = null;
            shownKey = key;
            cardChanged = false;
            if (!Models3D.Has(key)) return;

            holder = new GameObject($"3D {name}").transform;
            holder.SetParent(WorldFactory.Root, false);
            int copies = hasSlot ? slots.Length : 1;
            for (int i = 0; i < copies; i++)
            {
                var model = Models3D.Create(key, holder, Ghost).transform;
                if (hasSlot)
                {
                    // Halter-Koordinaten: -X = rechts, +Z = vorne, +Y = oben (siehe Models3D.Facing).
                    model.localPosition = new Vector3(-slots[i].x, slots[i].z, -slots[i].y);
                    model.localRotation = Quaternion.Euler(-slotTilt, 0f, 0f) * model.localRotation;
                    model.localScale *= slotScale;
                    if (card != null && grade > 0) Models3D.CreateSlabFaces(card, grade, model);
                    else if (card != null) Models3D.CreateCardFace(card, model);
                }
            }
            holder.rotation = Models3D.Facing(facing);
            modelRenderers = holder.GetComponentsInChildren<Renderer>(true);
            top = 0f;
            holder.position = Vector3.zero;
            foreach (var renderer in modelRenderers) top = Mathf.Max(top, -renderer.bounds.min.z);
            if (holder.GetComponentInChildren<SkinnedMeshRenderer>() != null)
            {
                figure = new FigureMotion(holder.GetChild(0).gameObject);
                holder.localScale = Vector3.one * FigureMotion.Scale;
                top = FigureMotion.Height;
            }
            shownColor = Color.white;
            if (source.color != Color.white) Tint(source.color);
        }

        void Tint(Color color)
        {
            shownColor = color;
            foreach (var renderer in modelRenderers)
            {
                if (color == Color.white)
                {
                    renderer.SetPropertyBlock(null);
                    continue;
                }
                for (int i = 0; i < renderer.sharedMaterials.Length; i++)
                {
                    var material = renderer.sharedMaterials[i];
                    if (material == null || !material.HasProperty("_BaseColor")) continue;
                    var c = Ghost ? color : material.GetColor("_BaseColor") * new Color(color.r, color.g, color.b, 1f);
                    block.Clear();
                    block.SetColor("_BaseColor", c);
                    renderer.SetPropertyBlock(block, i);
                }
            }
        }

        // ---------- Position ----------

        void PlaceObject()
        {
            if (shownKey == "storageDoor") facing = Vector2.right;
            else if (shownKey == "chair") FaceTable();
            holder.localScale = Vector3.one; // war es eben noch getragen?
            holder.SetPositionAndRotation(Anchor, Models3D.Facing(facing));
        }

        void PlaceInParent()
        {
            holder.SetPositionAndRotation(parentView.Anchor, Models3D.Facing(parentView.facing));
            // Müll auf dem Tisch wächst mit der Menge.
            if (shownKey == "wrappers") holder.localScale = Vector3.one * (0.6f + transform.localScale.x);
        }

        /// <summary>Getragenes meldet sich nur an: Die Figur legt es sich in die Hände, nachdem sie selbst bewegt wurde.</summary>
        void PlaceCarried()
        {
            parentView.carried = this;
            holder.localScale = Vector3.one * (shownKey == "box" ? 0.78f : 0.9f);
        }

        bool IsCarrying => carried != null && carried.holder != null && carried.transform.parent == transform;

        /// <summary>Hängt an den Händen, damit es beim Laufen mitwippt.</summary>
        void PlaceInHands()
        {
            bool box = carried.shownKey == "box";
            // Karton: seitlich gehalten. Einzelne Ware: mittig zwischen den Händen, der Müllsack hängt darunter.
            float reach = box ? 0.14f : 0.07f;
            float drop = box ? 0.25f : carried.top * 0.9f * (carried.shownKey == "trashBag" ? 0.95f : 0.5f);
            carried.facing = facing;
            carried.holder.SetPositionAndRotation(figure.Hands + (Vector3)facing * reach - Models3D.Up * drop, holder.rotation);
        }

        /// <summary>Ein Stuhl dreht sich zu dem Tisch, an dem er steht.</summary>
        void FaceTable()
        {
            checkTimer -= Time.unscaledDeltaTime;
            if (checkTimer > 0f) return;
            checkTimer = 0.5f;
            facing = DirectionTo(d => d.Type == Furniture.Table) ?? Vector2.down;
        }

        /// <summary>Richtung zum ersten passenden Möbelstück direkt nebenan.</summary>
        Vector2? DirectionTo(System.Predicate<DecoItem> match)
        {
            var cell = ShopGrid.WorldToCell(transform.position);
            foreach (var deco in GameManager.Instance.Decos)
            {
                var d = deco.Cell - cell;
                if (Mathf.Abs(d.x) + Mathf.Abs(d.y) == 1 && match(deco)) return d;
            }
            return null;
        }

        // ---------- Figuren ----------

        void PlacePerson()
        {
            Vector2 step = transform.position - lastPosition;
            float distance = step.magnitude;
            // Ein Sprung (Hinsetzen, Laden) ist keine Bewegung.
            if (distance > 0.6f) distance = 0f;
            float speed = Time.deltaTime > 0f ? distance / Time.deltaTime : 0f;
            var seat = Seat.None;

            if (speed > 0.25f)
            {
                stillTime = 0f;
                targetFacing = step.normalized;
            }
            else
            {
                float before = stillTime;
                stillTime += Time.deltaTime;
                // Kurz nach dem Stehenbleiben dorthin schauen, worum es geht.
                if (before < 0.15f && stillTime >= 0.15f) LookAtSurroundings();
                else if (source.flipX != lastFlip && stillTime > 0.15f) targetFacing = source.flipX ? Vector2.left : Vector2.right;
                if (stillTime > 0.1f) seat = SeatHere();
            }
            lastFlip = source.flipX;

            float angle = Vector2.SignedAngle(facing, targetFacing);
            float turn = Mathf.Clamp(angle, -TurnSpeed * Time.deltaTime, TurnSpeed * Time.deltaTime);
            facing = ((Vector2)(Quaternion.Euler(0f, 0f, turn) * facing)).normalized;

            figure.Animate(speed, !IsCarrying ? null : carried.shownKey == "box" ? FigureMotion.Carry : FigureMotion.Hold, seat != Seat.None, Hop > 0.001f);
            holder.SetPositionAndRotation(Above(transform.position, Hop), Models3D.Facing(facing));
            if (IsCarrying) PlaceInHands();
        }

        enum Seat { None, Chair, Couch }

        Seat SeatHere()
        {
            var cell = ShopGrid.WorldToCell(transform.position);
            foreach (var deco in GameManager.Instance.Decos)
            {
                if (deco.Cell != cell) continue;
                if (deco.Type == Furniture.Couch)
                {
                    targetFacing = Vector2.up; // Blick zum Fernseher an der hinteren Wand
                    return Seat.Couch;
                }
                if (deco.Type == Furniture.Chair)
                {
                    targetFacing = DirectionTo(d => d.Type == Furniture.Table) ?? targetFacing;
                    return Seat.Chair;
                }
            }
            return Seat.None;
        }

        /// <summary>Kunden schauen das Regal, die Vitrine, den Automaten oder den Spieltisch neben sich an.</summary>
        void LookAtSurroundings()
        {
            if (shownKey.StartsWith("player") && GetComponent<PlayerController>() != null) return;
            var game = GameManager.Instance;
            var cell = ShopGrid.WorldToCell(transform.position);
            foreach (var shelf in game.Shelves)
                if ((shelf.Cell - cell).sqrMagnitude == 1) { targetFacing = shelf.Cell - cell; return; }
            foreach (var showcase in game.Showcases)
                if ((showcase.Cell - cell).sqrMagnitude == 1) { targetFacing = showcase.Cell - cell; return; }
            targetFacing = DirectionTo(d => d.Type == Furniture.Arcade || d.Type == Furniture.GameTable) ?? targetFacing;
        }

        // ---------- Symbole ----------

        /// <summary>Laune, Fortschrittsbalken usw.: schweben über dem Objekt und schauen immer zur Kamera.</summary>
        void ShowIcon()
        {
            source.forceRenderingOff = true;
            if (icon == null)
            {
                holder = new GameObject($"Symbol {name}").transform;
                holder.SetParent(WorldFactory.Root, false);
                icon = holder.gameObject.AddComponent<SpriteRenderer>();
            }
            bool visible = source.enabled && parentView.isActiveAndEnabled;
            if (icon.enabled != visible) icon.enabled = visible;
            var camera = Camera.main;
            if (!visible || camera == null) return;
            icon.sprite = source.sprite;
            icon.color = source.color;
            icon.sortingOrder = 10000 + source.sortingOrder % 100;
            var offset = transform.position - parentView.transform.position;
            // In 2D saßen Symbole 0,75 Felder über der Mitte – in 3D knapp über dem Modell.
            float height = parentView.top + 0.2f + (offset.y - 0.75f) + parentView.Hop;
            holder.SetPositionAndRotation(Above(parentView.transform.position + Vector3.right * offset.x, height), camera.transform.rotation);
            holder.localScale = transform.lossyScale;
        }

        // ---------- Maus ----------

        /// <summary>Feld am Boden unter der Maus.</summary>
        public static Vector2Int GroundCell(Camera camera, Vector2 mouse) => ShopGrid.WorldToCell(PointAtHeight(camera.ScreenPointToRay(mouse), 0f));

        /// <summary>Feld des Objekts unter der Maus: berücksichtigt, dass Möbel in die Höhe ragen und Deko an der Wand hängt.</summary>
        public static Vector2Int PickCell(Camera camera, Vector2 mouse)
        {
            var ray = camera.ScreenPointToRay(mouse);
            var grid = GameManager.Instance.Grid;
            for (float height = 1f; height > 0f; height -= 0.1f)
            {
                var cell = ShopGrid.WorldToCell(PointAtHeight(ray, height));
                if (ShopGrid.IsInterior(cell) && !grid.IsWalkable(cell)) return cell;
            }
            var ground = PointAtHeight(ray, 0f);
            float back = ShopGrid.Height - 1;
            if (ground.y >= back && Mathf.Abs(ray.direction.y) > 0.001f)
                return new Vector2Int(Mathf.FloorToInt(ray.GetPoint((back - ray.origin.y) / ray.direction.y).x), ShopGrid.Height - 1);
            if (ground.x < 1f && Mathf.Abs(ray.direction.x) > 0.001f)
                return new Vector2Int(0, Mathf.FloorToInt(ray.GetPoint((1f - ray.origin.x) / ray.direction.x).y));
            return ShopGrid.WorldToCell(ground);
        }

        static Vector3 PointAtHeight(Ray ray, float height) => ray.GetPoint((-height - ray.origin.z) / ray.direction.z);
    }
}
