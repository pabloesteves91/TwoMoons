using UnityEngine;

namespace TwoMoons
{
    /// <summary>
    /// Bühne fürs Pack-Öffnen, weit weg vom Laden: Das Pack dreht sich, die Folie reißt oben ab, die Karten kommen heraus
    /// und die erste dreht sich um. Eine eigene Kamera filmt das in ein Bild, das CardScreensUI über das Spiel legt.
    /// </summary>
    public class PackStage : MonoBehaviour
    {
        /// <summary>So viele Menü-Pixel ist eine Einheit auf der Bühne breit (Karte: 0,84 × 1,12 = 216 × 288).</summary>
        const float PixelsPerUnit = 216f / 0.84f;
        const float FieldOfView = 20f;
        /// <summary>Mitte der aufgedeckten Karte im Menü, siehe CardScreensUI.DrawPack.</summary>
        const float CardY = (UiKit.VirtualHeight / 2f - 214f) / PixelsPerUnit;
        const float PackY = 0.16f;
        const int CardCount = 4;
        static readonly Vector3 CardSize = new Vector3(0.84f, 1.12f, 0.006f);
        static readonly Vector3 StripPivot = new Vector3(0.25f, 0.68f, 0f);

        // Ablauf in Sekunden
        const float TearEnd = 0.85f, PullStart = 0.95f, PullEnd = 1.6f, FlipStart = 1.55f;
        public const float Duration = 2.05f;

        Camera cam;
        RenderTexture picture;
        Transform pack, strip;
        PackMesh.Part bodyPart, stripPart;
        Mesh bodyMesh, stripMesh;
        Material foil, faceMaterial;
        readonly Transform[] cards = new Transform[CardCount];
        float shownTear = -1f;

        /// <summary>Druckbild des Packs; null, wenn es für das Produkt keins gibt.</summary>
        static Texture2D Cover(Product product) => Resources.Load<Texture2D>("Packs/" + product.SpriteKey);

        /// <summary>Baut die Bühne auf, oder null, wenn das Druckbild fehlt (dann bleibt das flache Bild).</summary>
        public static PackStage Create(Product product, CardDef firstCard)
        {
            var cover = Cover(product);
            if (cover == null) return null;
            var go = new GameObject("Pack-Bühne");
            go.transform.position = new Vector3(300f, 0f, 0f);
            var stage = go.AddComponent<PackStage>();
            stage.Build(cover, CardArt.Get(firstCard));
            stage.Pose(0f, -1f);
            return stage;
        }

        void Build(Texture cover, Texture face)
        {
            var lens = new GameObject("Kamera");
            lens.transform.SetParent(transform, false);
            float distance = UiKit.VirtualHeight / PixelsPerUnit / 2f / Mathf.Tan(FieldOfView / 2f * Mathf.Deg2Rad);
            lens.transform.localPosition = new Vector3(0f, 0f, -distance);
            cam = lens.AddComponent<Camera>();
            cam.fieldOfView = FieldOfView;
            cam.nearClipPlane = 1f;
            cam.farClipPlane = 20f;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = Color.clear;
            cam.allowHDR = false; // sonst geht die Durchsichtigkeit verloren
            cam.depth = -10f;

            foil = NewMaterial(cover, Color.white, 0.55f);
            var silver = NewMaterial(Texture2D.whiteTexture, new Color(0.78f, 0.8f, 0.86f), 0.6f);
            var paper = NewMaterial(Texture2D.whiteTexture, new Color(0.96f, 0.94f, 0.9f), 0.1f);
            var back = NewMaterial(CardArt.Back, Color.white, 0.25f);
            faceMaterial = NewMaterial(face, Color.white, 0.25f);

            pack = NewObject("Pack", transform).transform;
            bodyPart = PackMesh.Create(false);
            bodyMesh = CreateFoil("Tüte", bodyPart, Vector3.zero, silver, out _);
            stripPart = PackMesh.Create(true);
            stripMesh = CreateFoil("Streifen", stripPart, StripPivot, silver, out strip);

            for (int i = 0; i < CardCount; i++) cards[i] = CreateCard(i == 0 ? faceMaterial : paper, back, paper);
        }

        static Material NewMaterial(Texture texture, Color color, float smoothness)
        {
            var material = new Material(Models3D.Material(Models3D.Look.Palette));
            material.SetTexture("_BaseMap", texture);
            material.SetColor("_BaseColor", color);
            material.SetFloat("_Smoothness", smoothness);
            return material;
        }

        static GameObject NewObject(string name, Transform parent)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            return go;
        }

        Mesh CreateFoil(string name, PackMesh.Part part, Vector3 pivot, Material silver, out Transform holder)
        {
            var mesh = new Mesh { name = name, subMeshCount = 2 };
            mesh.MarkDynamic();
            mesh.vertices = part.Vertices;
            mesh.uv = part.Uvs;
            mesh.SetTriangles(part.Outside, 0);
            mesh.SetTriangles(part.Inside, 1);
            holder = NewObject(name, pack).transform;
            holder.localPosition = pivot;
            var go = NewObject("Folie", holder);
            go.transform.localPosition = -pivot;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterials = new[] { foil, silver };
            return mesh;
        }

        /// <summary>Karte mit der Rückseite zum Betrachter; das Kartenbild ist auf der abgewandten Seite.</summary>
        Transform CreateCard(Material face, Material back, Material edge)
        {
            float x = CardSize.x / 2f, y = CardSize.y / 2f, z = CardSize.z / 2f;
            var mesh = new Mesh { name = "Karte", subMeshCount = 3 };
            mesh.vertices = new[]
            {
                new Vector3(-x, -y, -z), new Vector3(-x, y, -z), new Vector3(x, y, -z), new Vector3(x, -y, -z),
                new Vector3(x, -y, z), new Vector3(x, y, z), new Vector3(-x, y, z), new Vector3(-x, -y, z),
            };
            mesh.uv = new[]
            {
                Vector2.zero, Vector2.up, Vector2.one, Vector2.right,
                Vector2.zero, Vector2.up, Vector2.one, Vector2.right,
            };
            mesh.normals = new[]
            {
                Vector3.back, Vector3.back, Vector3.back, Vector3.back,
                Vector3.forward, Vector3.forward, Vector3.forward, Vector3.forward,
            };
            mesh.SetTriangles(new[] { 4, 5, 6, 4, 6, 7 }, 0);
            mesh.SetTriangles(new[] { 0, 1, 2, 0, 2, 3 }, 1);
            mesh.SetTriangles(new[] { 3, 2, 5, 3, 5, 4, 7, 6, 1, 7, 1, 0, 1, 6, 5, 1, 5, 2, 7, 0, 3, 7, 3, 4 }, 2);
            var go = NewObject("Karte", transform);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterials = new[] { face, back, edge };
            return go.transform;
        }

        static float Phase(float time, float start, float end) => Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(start, end, time));

        /// <summary>
        /// Stellt alles für einen Zeitpunkt auf. <paramref name="idle"/>: Sekunden seit dem Erscheinen,
        /// <paramref name="time"/>: Sekunden seit dem Aufreißen, negativ = noch zu.
        /// </summary>
        public void Pose(float idle, float time)
        {
            float tear = Phase(time, 0f, TearEnd);
            if (tear != shownTear)
            {
                shownTear = tear;
                Refresh(bodyPart, bodyMesh, tear);
                Refresh(stripPart, stripMesh, tear);
            }

            // Zu: sanft pendeln. Beim Reißen gerade ausrichten und etwas in die Zugrichtung kippen.
            float calm = 1f - Phase(time, 0f, 0.25f);
            float pull = Mathf.InverseLerp(PullStart, PullEnd, time);
            float tug = Mathf.Sin(tear * Mathf.PI);
            pack.localPosition = new Vector3(0f, PackY + Mathf.Sin(idle * 1.7f) * 0.02f * calm - pull * pull * 2.6f, 0f);
            pack.localEulerAngles = new Vector3(4f * calm, Mathf.Sin(idle * 1.1f) * 22f * calm, -5f * tug);

            // Der Streifen fliegt nach dem Abreißen in hohem Bogen weg.
            float air = Mathf.Max(0f, time - TearEnd);
            strip.localPosition = StripPivot + new Vector3(1.3f * air, 1.5f * air - 3.4f * air * air + pull * pull * 2.6f, -0.9f * air);
            strip.localEulerAngles = new Vector3(60f * air, 0f, -210f * air);

            float rise = Phase(time, PullStart, PullEnd);
            float flip = Phase(time, FlipStart, Duration);
            for (int i = 0; i < CardCount; i++)
            {
                // Am Ende liegt der Stapel genau so wie danach im Menü: jede Karte 6 Pixel weiter rechts und 4 tiefer.
                var target = new Vector3(i * 6f, i * -4f, 0f) / PixelsPerUnit + new Vector3(0f, CardY, i * 0.01f);
                var inside = pack.localPosition + new Vector3(0f, -0.03f, (i - 1.5f) * 0.008f);
                if (time > PullStart) inside.y = PackY - 0.03f;
                var position = Vector3.Lerp(inside, target, rise);
                if (i == 0) position.z -= Mathf.Sin(flip * Mathf.PI) * 0.45f;
                cards[i].localPosition = position;
                var tilt = pack.localEulerAngles;
                cards[i].localEulerAngles = time > PullStart ? new Vector3(0f, i == 0 ? flip * 180f : 0f, 0f) : tilt;
            }
        }

        static void Refresh(PackMesh.Part part, Mesh mesh, float tear)
        {
            PackMesh.Update(part, tear);
            mesh.vertices = part.Vertices;
            mesh.uv = part.Uvs;
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
        }

        /// <summary>Bild der Bühne über den ganzen Bildschirm.</summary>
        public void Draw(float width)
        {
            // Doppelt so groß filmen und verkleinert zeigen glättet die Kanten.
            float scale = Mathf.Min(2f, 2160f / Screen.height);
            int w = Mathf.Max(1, Mathf.RoundToInt(Screen.width * scale)), h = Mathf.Max(1, Mathf.RoundToInt(Screen.height * scale));
            if (picture == null || picture.width != w || picture.height != h)
            {
                ReleasePicture();
                picture = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32) { filterMode = FilterMode.Bilinear };
                cam.targetTexture = picture;
                return; // im nächsten Bild ist es gefilmt
            }
            GUI.DrawTexture(new Rect(0f, 0f, width, UiKit.VirtualHeight), picture, ScaleMode.StretchToFill, true);
        }

        void ReleasePicture()
        {
            if (picture == null) return;
            cam.targetTexture = null;
            picture.Release();
            Destroy(picture);
        }

        void OnDestroy()
        {
            ReleasePicture();
            foreach (var renderer in GetComponentsInChildren<MeshRenderer>(true))
                foreach (var material in renderer.sharedMaterials) Destroy(material);
            foreach (var filter in GetComponentsInChildren<MeshFilter>(true)) Destroy(filter.sharedMesh);
        }
    }
}
