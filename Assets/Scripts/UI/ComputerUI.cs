using System;
using System.Collections.Generic;
using UnityEngine;

namespace TwoMoons
{
    /// <summary>
    /// Der Computer als Internet-Browser, gezeichnet genau auf den Bildschirm im Laden (siehe Computer und CameraFit).
    /// Jeder Tab ist eine eigene Seite; Kritiken und Statistik stehen in ComputerReports.cs, der Online-Shop in ComputerShop.cs.
    /// </summary>
    public partial class ComputerUI
    {
        class Site
        {
            public string Tab, Host, Path, Name, Slogan;
            public Color Color;
        }

        const int Goods = 0, Furnishing = 1, Prices = 2, Online = 3, Critics = 4, Stats = 5, Team = 6, Level = 7, Talents = 8;

        static readonly Site[] Sites =
        {
            new Site { Tab = "Ware", Host = "boosterbude.moon", Path = "/grosshandel", Name = "BoosterBude", Slogan = "Großhandel für Kartenläden · Lieferung sofort an den Eingang", Color = new Color(0.4f, 0.24f, 0.66f) },
            new Site { Tab = "Einrichtung", Host = "moebelmond.moon", Path = "/laden", Name = "MöbelMond", Slogan = "Lieferung sofort · mit [B] aufstellen · Deko macht den Laden gemütlicher", Color = new Color(0.08f, 0.47f, 0.45f) },
            new Site { Tab = "Preise", Host = "meinladen.moon", Path = "/preise", Name = "Preise & Aktionen", Slogan = "Teurer als der Marktwert schreckt Kunden ab, günstiger bringt mehr Verkäufe und Ruf", Color = new Color(0.16f, 0.45f, 0.24f) },
            new Site { Tab = "Online", Host = "kartenkiste.moon", Path = "/dein-shop", Name = "KartenKiste", Slogan = "Karten online verkaufen · am Pack-Tisch einpacken · ab in den Briefkasten vor der Tür", Color = new Color(0.62f, 0.16f, 0.4f) },
            new Site { Tab = "Kritiken", Host = "sternenblick.moon", Path = "/twomoons", Name = "Sternenblick", Slogan = "Was Kunden über deinen Laden schreiben", Color = new Color(0.6f, 0.36f, 0.02f) },
            new Site { Tab = "Statistik", Host = "meinladen.moon", Path = "/statistik", Name = "Laden-Statistik", Slogan = "Einnahmen, Gewinn und was sich am besten verkauft", Color = new Color(0.2f, 0.27f, 0.42f) },
            new Site { Tab = "Team", Host = "jobfuchs.moon", Path = "/bewerbungen", Name = "JobFuchs", Slogan = "Hier findet dein Laden Verstärkung", Color = new Color(0.76f, 0.36f, 0.08f) },
            new Site { Tab = "Level", Host = "ladenliga.moon", Path = "/dein-rang", Name = "LadenLiga", Slogan = "Was jedes Store-Level freischaltet", Color = new Color(0.62f, 0.2f, 0.14f) },
            new Site { Tab = "Talente", Host = "talentakademie.moon", Path = "/kurse", Name = "TalentAkademie", Slogan = "Mit jedem Level-Aufstieg bekommst du einen Fähigkeitspunkt", Color = new Color(0.16f, 0.33f, 0.66f) },
        };

        const float TabStrip = 34f, Toolbar = 34f, Banner = 52f;
        const float CardHeight = 216f, Gap = 10f;
        const int Columns = 3;
        /// <summary>So lange blendet eine Seite beim „Laden“ ein.</summary>
        const float LoadSeconds = 0.3f;
        /// <summary>Oberkante des Tutorial-Kastens, der am Computer unten über den Bildschirm ragt.</summary>
        const float TutorialTop = UiKit.VirtualHeight - 150f;

        static readonly Color Ink = new Color(0.13f, 0.14f, 0.18f), Muted = new Color(0.38f, 0.4f, 0.46f);
        static readonly Color GoodInk = new Color(0.08f, 0.48f, 0.22f), BadInk = new Color(0.76f, 0.17f, 0.13f);
        static readonly Color Idle = new Color(0.55f, 0.58f, 0.65f), CloseRed = new Color(0.85f, 0.25f, 0.2f);

        static GUIStyle priceTag, text, bold, small, heading, siteName, siteSlogan, tabStyle, address, button, card, pill, slider, thumb;
        static readonly Dictionary<string, Texture2D> photos = new Dictionary<string, Texture2D>();

        static GameManager Game => GameManager.Instance;

        readonly Stack<int> back = new Stack<int>(), forward = new Stack<int>();
        int tab;
        Vector2 scroll;
        /// <summary>Wann die Seite geöffnet wurde; negativ = die Kamera ist noch unterwegs.</summary>
        float loadedAt = -1f;
        string auctionMessage;
        Action askTestUnlock;

        // Laufende Reihe der Produktkacheln
        int column;
        Rect row;

        /// <param name="testUnlock">Test-Werkzeug „Level freischalten“, null = nicht anzeigen</param>
        public void Draw(Action testUnlock)
        {
            var camera = Camera.main;
            if (camera == null || !CameraFit.AtComputer)
            {
                loadedAt = -1f;
                return;
            }
            if (loadedAt < 0f) loadedAt = Time.unscaledTime;
            askTestUnlock = testUnlock;
            EnsureStyles();

            var screen = Computer.ScreenRect(camera);
            float width = screen.width, height = screen.height;
            GUI.BeginGroup(screen);
            DrawTabs(width);
            DrawToolbar(width);
            float top = TabStrip + Toolbar;
            DrawBanner(new Rect(0f, top, width, Banner));
            top += Banner;
            UiKit.DrawRect(new Rect(0f, top, width, height - top), new Color(0.95f, 0.955f, 0.97f));

            float bottom = Game.Guide != null && Game.Guide.Active ? Mathf.Min(height, TutorialTop - screen.y) : height;
            GUILayout.BeginArea(new Rect(14f, top, width - 16f, bottom - top));
            scroll = GUILayout.BeginScrollView(scroll);
            GUILayout.Space(10f);
            switch (tab)
            {
                case Goods: DrawGoods(); break;
                case Furnishing: DrawFurnishing(); break;
                case Prices: DrawPrices(); break;
                case Online: DrawOnline(); break;
                case Critics: DrawCritics(); break;
                case Stats: DrawStats(); break;
                case Team: DrawTeam(); break;
                case Level: DrawLevels(); break;
                default: DrawTalents(); break;
            }
            GUILayout.Space(10f);
            GUILayout.EndScrollView();
            GUILayout.EndArea();

            float loading = (Time.unscaledTime - loadedAt) / LoadSeconds;
            if (loading < 1f)
            {
                UiKit.DrawRect(new Rect(0f, top, width, height - top), new Color(1f, 1f, 1f, 1f - loading));
                UiKit.DrawRect(new Rect(0f, TabStrip + Toolbar - 2f, width * loading, 2f), Sites[Talents].Color);
            }
            GUI.EndGroup();
        }

        // ---------- Browser ----------

        void Open(int site)
        {
            tab = site;
            scroll = Vector2.zero;
            loadedAt = Time.unscaledTime;
        }

        void DrawTabs(float width)
        {
            UiKit.DrawRect(new Rect(0f, 0f, width, TabStrip), new Color(0.8f, 0.82f, 0.87f));
            // Jeder Tab so breit wie sein Text, der Rest wird gleich verteilt.
            float rest = width - 48f;
            for (int i = 0; i < Sites.Length; i++) rest -= tabStyle.CalcSize(TabLabel(i)).x;
            float x = 6f;
            for (int i = 0; i < Sites.Length; i++)
            {
                var label = TabLabel(i);
                float tabWidth = tabStyle.CalcSize(label).x + rest / Sites.Length;
                var area = new Rect(x, 6f, tabWidth - 3f, TabStrip - 6f);
                x += tabWidth;
                // Unten länger als die Leiste: die Adresszeile verdeckt die unteren runden Ecken.
                var shape = new Rect(area.x, area.y, area.width, area.height + 8f);
                if (i == tab) Fill(shape, Color.white);
                else if (area.Contains(Event.current.mousePosition)) Fill(shape, new Color(0.88f, 0.9f, 0.94f));
                Fill(new Rect(area.x + 7f, area.y + 8f, 11f, 11f), Sites[i].Color);
                if (GUI.Button(new Rect(area.x + 22f, area.y, area.width - 22f, area.height), label, tabStyle) && i != tab)
                {
                    SoundManager.Play(Sfx.UiClick);
                    back.Push(tab);
                    forward.Clear();
                    Open(i);
                }
            }
            if (Button(new Rect(width - 36f, 5f, 30f, 23f), "×", CloseRed)) Game.ComputerOpen = false;
        }

        static readonly GUIContent tabLabel = new GUIContent();

        static GUIContent TabLabel(int site)
        {
            tabLabel.text = site == Talents && Game.SkillPoints > 0 ? $"{Sites[site].Tab} ({Game.SkillPoints})" : Sites[site].Tab;
            return tabLabel;
        }

        void DrawToolbar(float width)
        {
            var area = new Rect(0f, TabStrip, width, Toolbar);
            UiKit.DrawRect(area, Color.white);
            if (HistoryButton(new Rect(8f, area.y + 5f, 28f, 24f), "←", back)) { forward.Push(tab); Open(back.Pop()); }
            if (HistoryButton(new Rect(40f, area.y + 5f, 28f, 24f), "→", forward)) { back.Push(tab); Open(forward.Pop()); }
            var line = new Rect(76f, area.y + 5f, width - 160f, 24f);
            Fill(line, new Color(0.92f, 0.93f, 0.95f));
            GUI.Label(new Rect(line.x + 12f, line.y, line.width - 20f, line.height), $"https://www.{Sites[tab].Host}{Sites[tab].Path}", address);
            GUI.Label(new Rect(width - 78f, line.y, 72f, line.height), "[Esc] zu", address);
        }

        static bool HistoryButton(Rect rect, string label, Stack<int> history)
        {
            GUI.enabled = history.Count > 0;
            bool clicked = Button(rect, label, Idle);
            GUI.enabled = true;
            return clicked;
        }

        void DrawBanner(Rect area)
        {
            var site = Sites[tab];
            UiKit.DrawRect(area, site.Color);
            GUI.Label(new Rect(area.x + 16f, area.y + 4f, area.width - 200f, 28f), site.Name, siteName);
            GUI.Label(new Rect(area.x + 16f, area.y + 30f, area.width - 200f, 18f), site.Slogan, siteSlogan);
            var money = new Rect(area.xMax - 176f, area.y + 11f, 160f, 30f);
            GUI.Label(money, $"Geld: {Money.Format(Game.MoneyCents)}", pill);
        }

        // ---------- Bausteine ----------

        /// <summary>Gefülltes Rechteck mit runden Ecken.</summary>
        static void Fill(Rect rect, Color color)
        {
            GUI.backgroundColor = color;
            GUI.Box(rect, GUIContent.none, pill);
            GUI.backgroundColor = Color.white;
        }

        static bool Button(Rect rect, string label, Color color)
        {
            GUI.backgroundColor = color;
            bool clicked = GUI.Button(rect, label, button);
            GUI.backgroundColor = Color.white;
            if (clicked) SoundManager.Play(Sfx.UiClick);
            return clicked;
        }

        static bool Button(string label, Color color, float height, params GUILayoutOption[] options)
        {
            GUI.backgroundColor = color;
            var all = new List<GUILayoutOption>(options) { GUILayout.Height(height) };
            bool clicked = GUILayout.Button(label, button, all.ToArray());
            GUI.backgroundColor = Color.white;
            if (clicked) SoundManager.Play(Sfx.UiClick);
            return clicked;
        }

        static void Photo(Rect rect, string key)
        {
            if (!photos.TryGetValue(key, out var photo) || photo == null)
                photos[key] = photo = Resources.Load<Texture2D>("Shop/" + key);
            if (photo != null) GUI.DrawTexture(rect, photo, ScaleMode.ScaleToFit);
        }

        static void Photo(string key, float size) =>
            Photo(GUILayoutUtility.GetRect(size, size, GUILayout.Width(size), GUILayout.Height(size)), key);

        void Heading(string label)
        {
            column = 0;
            GUILayout.Label(label, heading);
        }

        /// <summary>
        /// Eine Produktkachel im Raster. <paramref name="status"/> steht statt des Knopfs (z. B. „gebaut“),
        /// bei zu niedrigem Level steht dort „ab Level …“.
        /// </summary>
        bool ProductCard(string photo, string name, string description, int cost, int minLevel, string status, bool available, string verb)
        {
            if (column % Columns == 0)
            {
                row = GUILayoutUtility.GetRect(10f, CardHeight, GUILayout.ExpandWidth(true));
                GUILayout.Space(Gap);
            }
            float width = (row.width - Gap * (Columns - 1)) / Columns;
            var area = new Rect(row.x + column % Columns * (width + Gap), row.y, width, CardHeight);
            column++;

            bool locked = status == null && minLevel > Game.StoreLevel;
            if (locked) status = $"ab Level {minLevel}";
            GUI.Box(area, GUIContent.none, card);
            GUI.color = locked ? UiKit.Dimmed : Color.white;
            Photo(new Rect(area.x + 10f, area.y + 6f, area.width - 20f, 96f), photo);
            GUI.Label(new Rect(area.x + 12f, area.y + 104f, area.width - 24f, 20f), name, bold);
            GUI.Label(new Rect(area.x + 12f, area.y + 124f, area.width - 24f, 50f), description, small);
            float bottom = area.yMax - 36f;
            GUI.Label(new Rect(area.x + 12f, bottom, area.width - 110f, 28f), Money.Format(cost), priceTag);
            GUI.color = Color.white;
            var right = new Rect(area.xMax - 98f, bottom, 88f, 28f);
            if (status != null)
            {
                GUI.backgroundColor = new Color(0.88f, 0.89f, 0.93f);
                GUI.Label(right, status, pill);
                GUI.backgroundColor = Color.white;
                return false;
            }
            GUI.enabled = available && Game.MoneyCents >= cost;
            bool clicked = Button(right, verb, Sites[tab].Color);
            GUI.enabled = true;
            return clicked;
        }

        // ---------- Ware und Einrichtung ----------

        void DrawGoods()
        {
            DrawAuction();
            Heading("Sortiment");
            foreach (var option in Catalog.Orders)
                if (ProductCard(Catalog.Get(option.Product).SpriteKey, option.Name, option.Description, Game.CostOf(option), option.MinLevel, null, true, "Kaufen"))
                    Game.Order(option);
        }

        void DrawFurnishing()
        {
            Heading("Möbel & Deko");
            // Lagerraum: eine Tür in der linken Wand, kein Möbelstück zum Aufstellen.
            if (ProductCard("storageDoor", "Lagerraum", "Tür in der linken Wand: Kartons einlagern, du und dein Mitarbeiter holt dort Nachschub",
                    GameManager.StorageCost, 1, Game.StorageBuilt ? "gebaut" : null, true, "Bauen"))
                Game.BuildStorage();
            foreach (var option in Catalog.Furnishings)
                if (ProductCard(FurnitureCatalog.Get(option.Furniture).SpriteKey, option.Name, option.Description, Game.CostOf(option), option.MinLevel, null, true, "Kaufen"))
                    Game.Order(option);

            Heading("Umbau & Laden-Upgrades");
            if (ProductCard("extension", "Ladenerweiterung", "Der Laden wird nach rechts 10 Felder breiter · Umbau nur morgens vor Ladenöffnung",
                    GameManager.ExtensionCost, GameManager.ExtensionLevel, ShopGrid.Expanded ? "gebaut" : null, Game.Phase == GamePhase.Preparation, "Bauen"))
                Game.BuildExtension();
            foreach (var upgrade in Upgrades.All)
                if (ProductCard("upgrade" + upgrade.Id, upgrade.Name, upgrade.Description, upgrade.Cost, upgrade.MinLevel,
                        Game.Upgrades.Has(upgrade.Id) ? "eingebaut" : null, true, "Kaufen"))
                    Game.BuyUpgrade(upgrade);
        }

        /// <summary>Sammler-Auktion (jeden 7. Tag ab Level 5) oben beim Großhandel.</summary>
        void DrawAuction()
        {
            if (Game.StoreLevel < Auction.MinLevel) return;
            if (Game.AuctionLots.Count == 0)
            {
                GUILayout.Label($"Sammler-Auktion: nächste an Tag {Auction.NextAuctionDay(Game.Day)}", small);
                return;
            }
            Heading("Sammler-Auktion – heute!");
            GUILayout.BeginVertical(card);
            GUILayout.Label("Biete mit – die anderen Sammler steigen irgendwann aus. Wer zuletzt bietet, gewinnt.", small);
            foreach (var lot in Game.AuctionLots)
            {
                var item = lot.Card;
                if (item == null) continue;
                GUILayout.BeginHorizontal();
                var cardRect = GUILayoutUtility.GetRect(42f, 56f, GUILayout.Width(42f), GUILayout.Height(56f));
                if (lot.grade > 0) CardUI.DrawSlab(cardRect, item, lot.grade);
                else CardUI.Draw(cardRect, item, true);
                GUILayout.BeginVertical();
                string grade = lot.grade > 0 ? Grading.Label(lot.grade) : "unbewertet";
                GUILayout.Label($"{item.Name} · {grade} · Wert {Money.Format(lot.Value)}", bold);
                string status = lot.state == 1 ? $"Gewonnen für {Money.Format(lot.price)}!"
                    : lot.state == 2 ? $"An einen anderen Sammler verkauft ({Money.Format(lot.price)})"
                    : $"Höchstgebot: {Money.Format(lot.price)} (anderer Sammler) · dein nächstes Gebot: {Money.Format(lot.price + lot.Step)}";
                GUILayout.Label(status, text);
                GUILayout.EndVertical();
                GUILayout.FlexibleSpace();
                if (lot.state == 0)
                {
                    GUI.enabled = Game.MoneyCents >= lot.price + lot.Step;
                    if (Button("Bieten", Sites[tab].Color, 30f, GUILayout.Width(80f))) auctionMessage = Auction.Bid(lot);
                    GUI.enabled = true;
                    if (Button("Aussteigen", Idle, 30f, GUILayout.Width(96f))) Auction.Pass(lot);
                }
                GUILayout.EndHorizontal();
            }
            if (auctionMessage != null) GUILayout.Label(auctionMessage, bold);
            GUILayout.EndVertical();
            GUILayout.Space(Gap);
        }

        // ---------- Preise ----------

        static string CategoryName(ProductCategory category)
        {
            switch (category)
            {
                case ProductCategory.Pack: return "Booster";
                case ProductCategory.Accessory: return "Zubehör";
                case ProductCategory.Drink: return "Getränke";
                case ProductCategory.Print: return "3D-Drucke";
                case ProductCategory.BoardGame: return "Brettspiele";
                default: return category.ToString();
            }
        }

        Color Choice(bool selected) => selected ? Sites[tab].Color : Idle;

        /// <summary>Tagesaktionen: nur morgens vor Ladenöffnung änderbar.</summary>
        void DrawPromotions()
        {
            var promos = Game.Promotions;
            bool editable = Game.Phase == GamePhase.Preparation;
            Heading("Aktionen heute");
            GUILayout.BeginVertical(card);
            GUILayout.Label(editable
                ? "Gelten nur für heute. Rabatt macht Kunden zufriedener und sie kaufen mehr – aber du verdienst weniger pro Stück."
                : "Aktionen kann man nur morgens vor Ladenöffnung ändern.", small);
            GUI.enabled = editable;

            foreach (var category in Promotions.Categories)
            {
                if (!Array.Exists(Catalog.Products, p => p.Category == category && p.MinLevel <= Game.StoreLevel)) continue;
                GUILayout.BeginHorizontal();
                GUILayout.Label($"Rabatt {CategoryName(category)}", text, GUILayout.Width(170f));
                int current = promos.Discount(category);
                foreach (int step in Promotions.DiscountSteps)
                    if (Button(step == 0 ? "Kein" : $"−{step} %", Choice(current == step), 26f)) promos.SetDiscount(category, step);
                GUILayout.EndHorizontal();
            }

            GUILayout.BeginHorizontal();
            GUILayout.Label($"Flyer verteilen ({Money.Format(Promotions.FlyerCost)}): heute mehr Kunden", text);
            if (Button(promos.Flyer ? "Bestellt" : "Bestellen", Choice(promos.Flyer), 26f, GUILayout.Width(110f))) Game.ToggleFlyer();
            GUILayout.EndHorizontal();

            GUILayout.BeginHorizontal();
            GUILayout.Label("„3 für 2“ auf Booster: jeder dritte gratis", text);
            if (Button(promos.BundleDeal ? "An" : "Aus", Choice(promos.BundleDeal), 26f, GUILayout.Width(110f))) promos.BundleDeal = !promos.BundleDeal;
            GUILayout.EndHorizontal();

            GUI.enabled = true;
            GUILayout.EndVertical();
            GUILayout.Space(Gap);
        }

        void DrawPrices()
        {
            DrawPromotions();
            Heading("Verkaufspreise");
            foreach (var product in Catalog.Products)
            {
                if (product.MinLevel > Game.StoreLevel || product.Category == ProductCategory.Promo ||
                    product.Category == ProductCategory.Supply || product.Category == ProductCategory.Trash || product.Category == ProductCategory.Mail) continue;
                int price = Game.GetPrice(product);

                GUILayout.BeginHorizontal(card);
                Photo(product.SpriteKey, 72f);
                GUILayout.Space(10f);
                GUILayout.BeginVertical();
                GUILayout.BeginHorizontal();
                GUILayout.Label(product.Name, bold);
                GUILayout.FlexibleSpace();
                GUILayout.Label($"Einkauf {Money.Format(product.BuyPrice)} · Marktwert {Money.Format(product.MarketValue)}", text);
                GUILayout.EndHorizontal();

                GUILayout.BeginHorizontal();
                GUILayout.Label("Dein Preis", text, GUILayout.Width(80f));
                // Schieberegler in 10-Cent-Schritten.
                float euros = GUILayout.HorizontalSlider(price / 100f, GameManager.MinPriceFor(product) / 100f, GameManager.MaxPriceFor(product) / 100f, slider, thumb, GUILayout.Height(20f));
                int newPrice = Mathf.RoundToInt(euros * 10f) * 10;
                if (newPrice != price) Game.SetPrice(product, newPrice);
                GUILayout.Label(Money.Format(price), bold, GUILayout.Width(80f));
                GUILayout.EndHorizontal();

                string unit = product.Category == ProductCategory.Pack ? "Pack" : "Stück";
                int discount = Game.Promotions.Discount(product.Category);
                int sale = discount > 0 ? Game.GetSalePrice(product) : price;
                int profit = sale - product.BuyPrice;
                string today = discount > 0 ? $"Heute −{discount} %: {Money.Format(sale)} · " : "";
                Colored($"{today}Gewinn pro {unit}: {Money.Format(profit)}   ·   {PriceVerdict(sale, product.MarketValue)}", text, profit > 0 ? GoodInk : BadInk);
                GUILayout.EndVertical();
                GUILayout.EndHorizontal();
                GUILayout.Space(Gap);
            }
        }

        static string PriceVerdict(int price, int marketValue)
        {
            float ratio = price / (float)marketValue;
            if (ratio <= 0.85f) return "Schnäppchen!";
            if (ratio <= 1f) return "Fairer Preis";
            if (ratio <= 1.3f) return "Etwas teuer";
            return "Viel zu teuer";
        }

        // ---------- Team, Level, Talente ----------

        void DrawTeam()
        {
            Heading(Game.Staff == null ? "Neue Bewerbung" : "Dein Team");
            GUILayout.BeginHorizontal(card);
            FigureArt.Draw("employee", GUILayoutUtility.GetRect(180f, 180f, GUILayout.Width(180f), GUILayout.Height(180f)));
            GUILayout.Space(12f);
            GUILayout.BeginVertical();
            var staff = Game.Staff;
            GUILayout.Label(Employee.Name, heading);
            if (Game.StoreLevel < 3)
            {
                GUILayout.Label("Ab Store-Level 3 kannst du einen Mitarbeiter einstellen.", text);
            }
            else
            {
                GUILayout.Label(staff == null
                    ? $"{Employee.Name} sucht einen Job! Lohn: {Money.Format(Employee.DailyWage)} pro Tag (wird abends abgezogen)."
                    : $"{Employee.Name} arbeitet bei dir · Lohn {Money.Format(Employee.DailyWage)} pro Tag", text);
                GUILayout.Space(8f);
                GUILayout.Label(staff == null ? "Einstellen als:" : "Aufgabe:", bold);
                RoleButton(Employee.Role.Register, "An der Kasse kassieren und Karten ankaufen");
                RoleButton(Employee.Role.Restock, "Regale aus Kartons auffüllen");
                if (staff != null)
                {
                    GUILayout.Space(8f);
                    if (Button("Entlassen", CloseRed, 28f, GUILayout.Width(120f))) Game.Fire();
                }
            }
            GUILayout.EndVertical();
            GUILayout.EndHorizontal();
        }

        void RoleButton(Employee.Role role, string label)
        {
            bool active = Game.Staff != null && Game.Staff.Job == role;
            if (Button(active ? "[x] " + label : label, Choice(active || Game.Staff == null), 32f)) Game.Hire(role);
        }

        /// <summary>Alle Store-Level mit ihren Freischaltungen: erreicht, aktuell, noch gesperrt.</summary>
        void DrawLevels()
        {
            int current = Game.StoreLevel;
            Heading($"Laden-Erfahrung: {Game.Xp} XP");
            if (askTestUnlock != null && current < StoreLevels.Max)
            {
                if (Button($"TEST: Level {current + 1} freischalten", Idle, 28f)) askTestUnlock();
                GUILayout.Space(Gap);
            }
            for (int level = 1; level <= StoreLevels.Max; level++)
            {
                bool reached = level <= current;
                string status = level == current ? "aktuelles Level" : reached ? "erreicht" : $"ab {StoreLevels.XpFor(level)} XP + Kapitel {level - 1}";
                var ink = level == current ? Sites[tab].Color : reached ? GoodInk : Muted;

                GUILayout.BeginVertical(card);
                GUILayout.BeginHorizontal();
                Colored($"Level {level}: {StoreLevels.Title(level)}", bold, ink);
                GUILayout.FlexibleSpace();
                Colored(status, text, ink);
                GUILayout.EndHorizontal();
                foreach (string unlock in StoreLevels.UnlocksFor(level))
                    Colored($"{(reached ? "[x]" : "[  ]")}  {unlock}", text, reached ? Ink : Muted);
                GUILayout.EndVertical();
                GUILayout.Space(Gap);
            }
        }

        /// <summary>Fähigkeiten: ein Punkt pro Level-Aufstieg, frei wählbar.</summary>
        void DrawTalents()
        {
            int points = Game.SkillPoints;
            Heading(points == 1 ? "Du hast 1 freien Fähigkeitspunkt" : $"Du hast {points} freie Fähigkeitspunkte");
            foreach (var skill in Skills.All)
            {
                bool learned = Game.Skills.Has(skill.Id);
                GUILayout.BeginHorizontal(card);
                GUILayout.BeginVertical();
                Colored(skill.Name, bold, learned ? GoodInk : Ink);
                GUILayout.Label(skill.Description, text);
                GUILayout.EndVertical();
                GUILayout.FlexibleSpace();
                if (learned)
                    Colored("gelernt", bold, GoodInk, GUILayout.Width(90f), GUILayout.Height(36f));
                else
                {
                    GUI.enabled = points > 0;
                    if (Button("Lernen", Sites[tab].Color, 34f, GUILayout.Width(90f))) Game.LearnSkill(skill.Id);
                    GUI.enabled = true;
                }
                GUILayout.EndHorizontal();
                GUILayout.Space(Gap);
            }
        }

        // ---------- Stile ----------

        /// <summary>Text in eigener Farbe; GUI.color würde dunkle Schrift nur noch dunkler machen.</summary>
        static void Colored(string label, GUIStyle style, Color color, params GUILayoutOption[] options)
        {
            var before = style.normal.textColor;
            style.normal.textColor = color;
            GUILayout.Label(label, style, options);
            style.normal.textColor = before;
        }

        static GUIStyle TextStyle(int size, Color color, FontStyle weight = FontStyle.Normal, bool wrap = false, TextAnchor alignment = TextAnchor.MiddleLeft)
        {
            var style = new GUIStyle(GUI.skin.label) { fontSize = size, fontStyle = weight, wordWrap = wrap, alignment = alignment };
            style.normal.textColor = style.hover.textColor = color;
            return style;
        }

        static void EnsureStyles()
        {
            if (card != null && card.normal.background != null) return;

            text = TextStyle(14, Ink, wrap: true, alignment: TextAnchor.UpperLeft);
            bold = TextStyle(14, Ink, FontStyle.Bold);
            small = TextStyle(12, Muted, wrap: true, alignment: TextAnchor.UpperLeft);
            heading = TextStyle(18, Ink, FontStyle.Bold);
            siteName = TextStyle(21, Color.white, FontStyle.Bold);
            priceTag = TextStyle(17, Ink, FontStyle.Bold);
            siteSlogan = TextStyle(12, new Color(1f, 1f, 1f, 0.88f));
            tabStyle = TextStyle(12, Ink, FontStyle.Bold);
            tabStyle.margin = tabStyle.padding = new RectOffset(0, 0, 0, 0);
            address = TextStyle(13, Muted);

            EnsureReportStyles();
            var white = Rounded(6, Color.white, Color.white);
            var border = new RectOffset(6, 6, 6, 6);
            pill = TextStyle(13, Ink, FontStyle.Bold, alignment: TextAnchor.MiddleCenter);
            pill.normal.background = white;
            pill.border = border;
            // Weiß mit Einfärbung über GUI.backgroundColor; unter der Maus etwas dunkler.
            button = new GUIStyle(pill) { fontSize = 14, margin = new RectOffset(4, 4, 4, 4), padding = new RectOffset(4, 4, 2, 2) };
            var darker = Rounded(6, new Color(0.84f, 0.84f, 0.84f), new Color(0.84f, 0.84f, 0.84f));
            button.normal.textColor = button.hover.textColor = button.active.textColor = button.focused.textColor = Color.white;
            button.focused.background = white;
            button.hover.background = button.active.background = darker;

            card = new GUIStyle(GUIStyle.none) { border = border, padding = new RectOffset(12, 12, 8, 10) };
            card.normal.background = Rounded(6, Color.white, new Color(0.83f, 0.85f, 0.89f));

            slider = new GUIStyle(GUIStyle.none) { margin = new RectOffset(4, 10, 4, 4), border = new RectOffset(3, 3, 0, 0) };
            slider.normal.background = Texture(7, 20, (x, y) => y >= 8 && y < 12 ? new Color(0.76f, 0.79f, 0.85f) : Color.clear);
            thumb = new GUIStyle(GUIStyle.none) { fixedWidth = 20f, border = new RectOffset(9, 9, 9, 9) };
            thumb.normal.background = Rounded(9, Sites[Prices].Color, Color.white);
        }

        /// <summary>Kästchen mit runden Ecken und 1 Pixel Rand, wird als Neuner-Kachel gestreckt.</summary>
        static Texture2D Rounded(int radius, Color fill, Color edge)
        {
            int size = radius * 2 + 2;
            return Texture(size, size, (x, y) =>
            {
                float dx = Mathf.Max(0f, Mathf.Abs(x + 0.5f - size * 0.5f) - 1f), dy = Mathf.Max(0f, Mathf.Abs(y + 0.5f - size * 0.5f) - 1f);
                float inside = radius - Mathf.Sqrt(dx * dx + dy * dy);
                var color = Color.Lerp(edge, fill, Mathf.Clamp01(inside - 0.5f));
                color.a *= Mathf.Clamp01(inside + 0.5f);
                return color;
            });
        }

        static Texture2D Texture(int width, int height, Func<int, int, Color> paint)
        {
            // Wie UiKit.Solid: ausdrücklich sRGB, sonst sind die Farben im Linear-Farbraum zu hell.
            var texture = new Texture2D(width, height, TextureFormat.RGBA32, false, false) { hideFlags = HideFlags.HideAndDontSave, wrapMode = TextureWrapMode.Clamp };
            for (int y = 0; y < height; y++)
                for (int x = 0; x < width; x++)
                {
                    var color = paint(x, y);
                    texture.SetPixel(x, y, texture.isDataSRGB ? color : color.linear);
                }
            texture.Apply();
            return texture;
        }
    }
}
