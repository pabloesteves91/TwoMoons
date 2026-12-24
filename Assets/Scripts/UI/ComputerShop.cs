using System.Collections.Generic;
using UnityEngine;

namespace TwoMoons
{
    /// <summary>Browser-Seite „KartenKiste“: Karten aus dem Sammelbuch online anbieten.</summary>
    public partial class ComputerUI
    {
        /// <summary>Breite des Kartenrasters aus dem letzten Bild; beim Layout-Durchlauf kennt Unity sie noch nicht.</summary>
        float gridWidth = 780f;

        void DrawOnline()
        {
            if (Game.StoreLevel < OnlineShop.MinLevel)
            {
                Heading($"Ab Store-Level {OnlineShop.MinLevel}");
                GUILayout.Label("Dann kannst du hier Karten aus deinem Sammelbuch verschicken.", text);
                return;
            }
            var shop = Game.Online;
            Heading($"Deine Angebote ({shop.Listings.Count} von {OnlineShop.MaxListings})");
            if (shop.Listings.Count == 0) GUILayout.Label("Klick unten auf eine Karte, um sie anzubieten.", text);
            // Kopie: „Zurückziehen“ ändert die Liste.
            foreach (var listing in new List<Listing>(shop.Listings)) DrawListing(shop, listing);

            Heading("Aus dem Sammelbuch anbieten");
            DrawOwnedCards(shop);
        }

        void DrawListing(OnlineShop shop, Listing listing)
        {
            var item = listing.Card;
            GUILayout.BeginHorizontal(card);
            CardUI.Draw(GUILayoutUtility.GetRect(54f, 72f, GUILayout.Width(54f), GUILayout.Height(72f)), item, true);
            GUILayout.Space(12f);
            GUILayout.BeginVertical();
            GUILayout.BeginHorizontal();
            GUILayout.Label(item.Name, bold);
            GUILayout.FlexibleSpace();
            GUILayout.Label($"{CardDatabase.RarityName(item.Rarity)} · Marktwert {Money.Format(item.Value)}", text);
            GUILayout.EndHorizontal();

            if (listing.state == OnlineShop.State.Offered)
            {
                GUILayout.BeginHorizontal();
                float euros = GUILayout.HorizontalSlider(listing.price / 100f, item.Value * OnlineShop.MinRatio / 100f, item.Value * OnlineShop.MaxRatio / 100f,
                    slider, thumb, GUILayout.Height(20f));
                int price = Mathf.Max(10, Mathf.RoundToInt(euros * 10f) * 10);
                // Erst beim Schieben runden, sonst springt der Marktwert auf volle 10 Cent.
                if (Mathf.Abs(price - listing.price) >= 10) listing.price = price;
                GUILayout.Label(Money.Format(listing.price), bold, GUILayout.Width(80f));
                if (Button("Zurückziehen", Idle, 26f, GUILayout.Width(110f))) shop.Withdraw(listing);
                GUILayout.EndHorizontal();
                float demand = OnlineShop.Demand(listing.price, item.Value);
                Colored(demand >= 1.05f ? "Schnäppchen: geht schnell weg" : demand >= 0.8f ? "Fairer Preis: meist am selben Tag weg" : demand >= 0.35f ? "Etwas teuer: kann ein paar Tage dauern" : "Sehr teuer: kaum jemand kauft das",
                    text, demand >= 0.8f ? GoodInk : demand >= 0.35f ? Muted : BadInk);
            }
            else
            {
                Colored($"Verkauft an {listing.buyer} für {Money.Format(listing.price)}", bold, GoodInk);
                GUILayout.Label(listing.state == OnlineShop.State.Packed
                    ? "Eingepackt. Wirf das Päckchen in den Briefkasten vor der Tür, dann kommt das Geld."
                    : $"Einpacken am Pack-Tisch bis Ende {(listing.dueDay <= Game.Day ? "heute" : $"Tag {listing.dueDay}")}.", text);
            }
            GUILayout.EndVertical();
            GUILayout.EndHorizontal();
            GUILayout.Space(Gap);
        }

        void DrawOwnedCards(OnlineShop shop)
        {
            var owned = new List<CardDef>();
            foreach (var item in CardDatabase.All) if (Game.Collection.Count(item.Id) > 0) owned.Add(item);
            if (owned.Count == 0)
            {
                GUILayout.Label("Dein Sammelbuch ist noch leer. Öffne Booster am Pack-Tisch.", text);
                return;
            }
            // Doppelte zuerst, darin die wertvollsten: Die gibt man am ehesten her.
            owned.Sort((a, b) =>
            {
                int spare = (Game.Collection.Count(b.Id) > 1).CompareTo(Game.Collection.Count(a.Id) > 1);
                return spare != 0 ? spare : b.Value != a.Value ? b.Value.CompareTo(a.Value) : a.Id.CompareTo(b.Id);
            });
            GUILayout.Label("Doppelte Karten stehen vorne. Auch die letzte Karte lässt sich verkaufen, sie bleibt im Sammelbuch als entdeckt eingetragen.", small);

            const int columns = 8;
            const float space = 8f, line = 18f;
            var first = GUILayoutUtility.GetRect(10f, 1f, GUILayout.ExpandWidth(true));
            if (first.width > 100f) gridWidth = first.width;
            float width = (gridWidth - space * (columns - 1)) / columns, height = width * 4f / 3f;
            int rows = (owned.Count + columns - 1) / columns;
            var grid = GUILayoutUtility.GetRect(10f, rows * (height + line + space), GUILayout.ExpandWidth(true));
            bool full = shop.Listings.Count >= OnlineShop.MaxListings;
            for (int i = 0; i < owned.Count; i++)
            {
                var item = owned[i];
                var rect = new Rect(grid.x + i % columns * (width + space), grid.y + i / columns * (height + line + space), width, height);
                GUI.color = full ? UiKit.Dimmed : Color.white;
                CardUI.Draw(rect, item, true);
                GUI.color = Color.white;
                GUI.Label(new Rect(rect.x, rect.yMax, rect.width, line), $"{Game.Collection.Count(item.Id)}× · {Money.Format(item.Value)}", dayLabel);
                if (full || !GUI.Button(rect, GUIContent.none, GUIStyle.none)) continue;
                shop.Offer(item);
                SoundManager.Play(Sfx.Stock);
            }
        }
    }
}
