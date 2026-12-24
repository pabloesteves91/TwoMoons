using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace TwoMoons
{
    /// <summary>
    /// Startpunkt des Spiels: baut den Laden aus Code auf – fürs Hauptmenü, ein neues Spiel oder einen Spielstand.
    /// In der Szene braucht es nur dieses Objekt (und eine Kamera).
    /// </summary>
    public class GameBootstrap : MonoBehaviour
    {
        [SerializeField] SpriteLibrary sprites = null;
        [SerializeField] AudioLibrary sounds = null;

        static readonly Vector2Int[] StartDirt =
            { new Vector2Int(2, 3), new Vector2Int(7, 4), new Vector2Int(17, 5), new Vector2Int(12, 8), new Vector2Int(19, 7) };

        /// <summary>Volle Regale für den Laden im Hintergrund des Hauptmenüs.</summary>
        static readonly Vector2Int[] DemoShelves =
            { new Vector2Int(8, 6), new Vector2Int(12, 6), new Vector2Int(16, 6), new Vector2Int(10, 3), new Vector2Int(18, 3) };

        static GameBootstrap instance;
        GameObject world;

        /// <summary>
        /// Sicherheitsnetz: Fehlt in der gestarteten Szene das TwoMoons-Objekt (z. B. eine leere oder neue Szene),
        /// wird es automatisch angelegt – dann startet das Spiel trotzdem (mit Platzhalter-Bildern und -Sounds).
        /// </summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void EnsureBootstrap()
        {
            if (FindAnyObjectByType<GameBootstrap>() != null) return;
            Debug.LogWarning("TwoMoons: Diese Szene hat kein TwoMoons-Objekt – lege eins an. Für eigene Bilder die Szene Assets/Scenes/Kapitel1 öffnen.");
            new GameObject("TwoMoons").AddComponent<GameBootstrap>();
        }

        void Awake()
        {
            instance = this;
            Art.Init(sprites);
            SoundManager.Init(sounds);
            SetUpCamera();
            Models3D.SetUpLight(transform);
            gameObject.AddComponent<SoundManager>();
            ShopGrid.Expanded = false;
            Build(game => game.InitMainMenu());
        }

        public static void ShowMainMenu() => instance.StartCoroutine(instance.Rebuild(false, game => game.InitMainMenu()));

        public static void NewGame(int slot) => instance.StartCoroutine(instance.Rebuild(false, game => game.InitNewGame(slot)));

        public static void LoadGame(int slot)
        {
            var data = SaveSystem.Load(slot);
            if (data == null) return;
            Reload(slot, data);
        }

        /// <summary>Welt aus Spielstand-Daten neu aufbauen (Laden, oder nach dem Umbau des Ladens).</summary>
        public static void Reload(int slot, SaveData data, System.Action<GameManager> then = null) =>
            instance.StartCoroutine(instance.Rebuild(data.expanded, game =>
            {
                game.InitFromSave(slot, data);
                then?.Invoke(game);
            }));

        /// <summary>Alte Welt abbauen, einen Frame warten (damit alles wirklich weg ist), neue aufbauen.</summary>
        IEnumerator Rebuild(bool expanded, System.Action<GameManager> init)
        {
            Time.timeScale = 1f;
            if (world != null) Destroy(world);
            yield return null;
            ShopGrid.Expanded = expanded;
            Build(init);
        }

        void Build(System.Action<GameManager> init)
        {
            world = new GameObject("Welt");
            WorldFactory.Root = world.transform;

            var game = new GameObject("GameManager").AddComponent<GameManager>();
            game.transform.SetParent(world.transform);
            game.Grid = new GameObject("ShopGrid").AddComponent<ShopGrid>();
            game.Grid.transform.SetParent(world.transform);
            game.Grid.Init();

            BuildShop(game);
            game.Player = WorldFactory.SpawnPlayer(ShopGrid.PlayerStartCell);

            game.gameObject.AddComponent<CustomerSpawner>();
            game.gameObject.AddComponent<BuildController>();
            game.gameObject.AddComponent<Chapters>();
            game.gameObject.AddComponent<TournamentManager>();
            game.gameObject.AddComponent<TournamentUI>();
            game.gameObject.AddComponent<WorkshopUI>();
            game.gameObject.AddComponent<GameHUD>();
            game.gameObject.AddComponent<MainMenuUI>();
            game.gameObject.AddComponent<CardScreensUI>();
            game.gameObject.AddComponent<DuelUI>();
            game.gameObject.AddComponent<CutscenePlayer>();
            game.gameObject.AddComponent<Tutorial>();
            game.gameObject.AddComponent<StorageUI>();

            init(game);
        }

        /// <summary>Startzustand von Kapitel 1: ein Regal zum Aufstellen, ein Karton, fünf Flecken.</summary>
        public static void SetUpNewGameWorld(GameManager game)
        {
            game.AddToPlace(Furniture.Shelf);
            WorldFactory.SpawnBox(ShopGrid.DeliveryCells[0], Catalog.MonsteraPack, 12);
            foreach (var cell in StartDirt) WorldFactory.SpawnDirt(cell);
        }

        public static void SetUpDemoWorld(GameManager game)
        {
            foreach (var cell in DemoShelves)
                WorldFactory.SpawnShelf(cell).SetStock(Catalog.MonsteraPack, Shelf.Capacity);
            game.Player.transform.position = ShopGrid.CellToWorld(ShopGrid.StaffCells[0]);
        }

        static void SetUpCamera()
        {
            var camera = Camera.main;
            if (camera == null)
            {
                var go = new GameObject("Main Camera") { tag = "MainCamera" };
                camera = go.AddComponent<Camera>();
                go.AddComponent<AudioListener>();
            }
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = CameraFit.ShopBackground;
            if (camera.GetComponent<CameraFit>() == null) camera.gameObject.AddComponent<CameraFit>();
        }

        static void BuildShop(GameManager game)
        {
            var root = new GameObject("Laden").transform;
            root.SetParent(WorldFactory.Root);

            var floor = new List<Vector2Int>();
            var street = new List<Vector2Int>();
            for (int x = 0; x < ShopGrid.Width; x++)
            for (int y = 0; y < ShopGrid.Height; y++)
            {
                var cell = new Vector2Int(x, y);
                bool wall = ShopGrid.IsWall(cell);

                // Auch unter Wänden liegt Boden: Die vordere Wand ist schmaler als ihr Feld.
                (y == 0 ? street : floor).Add(cell);
                if (y == 0) continue;

                if (cell == ShopGrid.DoorCell)
                {
                    WorldFactory.CreateSprite("Tür", "door", ShopGrid.CellToWorld(cell), WorldFactory.FloorOrder, root);
                }
                else if (cell == ShopGrid.SignCell)
                {
                    WorldFactory.CreateSolid("Ladenschild", "sign", cell, root).AddComponent<ShopSign>();
                }
                else if (wall)
                {
                    WorldFactory.CreateSolid("Wand", "wall", cell, root);
                }
            }
            Models3D.CreateFloor("Boden", "floor", floor, root);
            Models3D.CreateFloor("Straße", "street", street, root).AddComponent<RainView>();

            // Unsichtbare Grenzen, damit die Figur nicht über die Straße davonläuft.
            for (int x = -1; x <= ShopGrid.Width; x++) WorldFactory.CreateBlocker(new Vector2Int(x, -1), root);
            WorldFactory.CreateBlocker(new Vector2Int(-1, 0), root);
            WorldFactory.CreateBlocker(new Vector2Int(ShopGrid.Width, 0), root);

            foreach (var cell in ShopGrid.CounterCells)
            {
                if (cell == ShopGrid.RegisterCell)
                    game.Register = WorldFactory.CreateSolid("Kasse", "register", cell, root).AddComponent<CashRegister>();
                else
                    WorldFactory.CreateSolid("Theke", "counter", cell, root);
            }

            WorldFactory.CreateSolid("Computer", "computer", ShopGrid.ComputerCell, root).AddComponent<Computer>();
            WorldFactory.CreateSolid("Pack-Tisch", "packTable", ShopGrid.PackTableCell, root).AddComponent<PackTable>();
            WorldFactory.CreateSolid("Müllcontainer", "container", ShopGrid.ContainerCell, root).AddComponent<TrashContainer>();
            WorldFactory.CreateSolid("Briefkasten", "mailbox", ShopGrid.MailboxCell, root).AddComponent<Mailbox>();

            CreateStoreSign(root);

            // Häuser gegenüber: nur in der Ich-Perspektive, sonst stünden sie der Kamera im Weg.
            if (Models3D.Has("streetView"))
            {
                var houses = Models3D.Create("streetView", new GameObject("Gegenüber").transform).transform.parent;
                houses.SetParent(root, false);
                houses.SetPositionAndRotation(new Vector3(ShopGrid.DoorCell.x, 0f, 0f), Models3D.Facing(Vector2.up));
                houses.gameObject.SetActive(false);
                CameraFit.Houses = houses.gameObject;
            }
        }

        /// <summary>TwoMoons-Schild außen an der Ladenfront, rechts neben der Tür – leicht nach hinten geneigt, damit man es von oben lesen kann.</summary>
        static void CreateStoreSign(Transform root)
        {
            var logo = Art.Logo;
            if (logo == null)
            {
                var texture = UiKit.LoadLogoTexture();
                if (texture == null) return;
                logo = Sprite.Create(texture, new Rect(0f, 0f, texture.width, texture.height), new Vector2(0.5f, 0.5f), 100f);
            }

            var sign = new GameObject("Ladenschild außen").transform;
            sign.SetParent(root, false);
            sign.position = View3D.Above(new Vector3(ShopGrid.DoorCell.x + 5f, 0.62f, 0f), 0.52f);
            // Vorderseite nach Süden und 40° nach oben gekippt.
            sign.rotation = Quaternion.LookRotation(Quaternion.AngleAxis(40f, Vector3.right) * Vector3.down, Models3D.Up);
            sign.localScale = Vector3.one * 0.82f;
            if (Models3D.Has("signBoard")) Models3D.Create("signBoard", sign);

            var front = new GameObject("TwoMoons-Logo").AddComponent<SpriteRenderer>();
            front.sprite = logo;
            front.transform.SetParent(sign, false);
            front.transform.localPosition = new Vector3(0f, 0f, 0.04f);
            // Bilder schauen nach -Z, die Vorderseite des Schilds ist +Z.
            front.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);
            front.transform.localScale = Vector3.one * Mathf.Min(2.7f / logo.bounds.size.x, 1.3f / logo.bounds.size.y);
        }
    }
}
