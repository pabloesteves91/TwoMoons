using System.Collections.Generic;
using UnityEngine;

namespace TwoMoons
{
    /// <summary>Browser-Seiten mit Rückblick: Kundenkritiken und Statistik.</summary>
    public partial class ComputerUI
    {
        // ---------- Kritiken ----------

        static readonly Color StarOn = new Color(0.93f, 0.6f, 0.08f), StarOff = new Color(0.82f, 0.84f, 0.88f);
        static Texture2D star;

        /// <summary>Fünf Sterne, halbe werden anteilig gefüllt.</summary>
        static void Stars(Rect rect, float stars)
        {
            if (star == null) star = Texture(48, 48, StarPixel);
            for (int i = 0; i < 5; i++)
            {
                var place = new Rect(rect.x + i * rect.height * 1.1f, rect.y, rect.height, rect.height);
                GUI.color = StarOff;
                GUI.DrawTexture(place, star);
                float part = Mathf.Clamp01(stars - i);
                if (part <= 0f) continue;
                GUI.color = StarOn;
                GUI.DrawTextureWithTexCoords(new Rect(place.x, place.y, place.width * part, place.height), star, new Rect(0f, 0f, part, 1f));
            }
            GUI.color = Color.white;
        }

        static Color StarPixel(int x, int y)
        {
            float dx = x + 0.5f - 24f, dy = y + 0.5f - 22f;
            // Winkel zur nächsten Spitze (eine zeigt nach oben), dann der Abstand zur Kante zwischen Spitze und Kerbe.
            float angle = Mathf.Abs(Mathf.Repeat(Mathf.Atan2(dx, dy) * Mathf.Rad2Deg + 36f, 72f) - 36f) * Mathf.Deg2Rad;
            float radius = Mathf.Sqrt(dx * dx + dy * dy);
            const float outer = 23f, inner = 10.5f, half = 36f * Mathf.Deg2Rad;
            float nx = inner * Mathf.Sin(half), ny = outer - inner * Mathf.Cos(half);
            float edge = (outer * nx - (radius * Mathf.Sin(angle) * ny + radius * Mathf.Cos(angle) * nx)) / Mathf.Sqrt(nx * nx + ny * ny);
            return new Color(1f, 1f, 1f, Mathf.Clamp01(edge + 0.5f));
        }

        void DrawCritics()
        {
            DrawWishes();
            var reviews = Game.Reviews;
            if (reviews.All.Count == 0)
            {
                Heading("Noch keine Bewertungen");
                GUILayout.Label("Sobald Kunden im Laden waren, schreiben manche hier, was ihnen gefallen hat und was nicht.", text);
                return;
            }

            GUILayout.BeginHorizontal(card);
            GUILayout.Label(reviews.Average.ToString("0.0", System.Globalization.CultureInfo.InvariantCulture).Replace('.', ','), bigNumber, GUILayout.Width(70f), GUILayout.Height(44f));
            Stars(GUILayoutUtility.GetRect(164f, 44f, GUILayout.Width(164f), GUILayout.Height(44f)).Shrink(9f), reviews.Average);
            GUILayout.Space(12f);
            GUILayout.BeginVertical();
            GUILayout.Label(reviews.All.Count == 1 ? "1 Bewertung" : $"{reviews.All.Count} Bewertungen", bold);
            GUILayout.Label(reviews.Tip != null ? $"Das wünschen sich die Kunden am meisten: {reviews.Tip}" : "Keine Beschwerden. Weiter so!", text);
            GUILayout.EndVertical();
            GUILayout.EndHorizontal();
            GUILayout.Space(Gap);

            foreach (var review in reviews.All)
            {
                GUILayout.BeginVertical(card);
                GUILayout.BeginHorizontal();
                Stars(GUILayoutUtility.GetRect(96f, 20f, GUILayout.Width(96f), GUILayout.Height(20f)).Shrink(2f), review.stars);
                GUILayout.Label(review.name, bold);
                GUILayout.FlexibleSpace();
                GUILayout.Label(review.day == Game.Day ? "heute" : $"Tag {review.day}", small);
                GUILayout.EndHorizontal();
                GUILayout.Label($"„{review.text}“", text);
                GUILayout.EndVertical();
                GUILayout.Space(Gap);
            }
        }

        /// <summary>Was Stammkunden versprochen ist.</summary>
        void DrawWishes()
        {
            var wishes = Game.Regulars.Wishes;
            if (wishes.Count == 0) return;
            Heading("Versprochen an Stammkunden");
            foreach (var wish in wishes)
            {
                GUILayout.BeginHorizontal(card);
                FigureArt.DrawHead(wish.Who.Guest, GUILayoutUtility.GetRect(52f, 52f, GUILayout.Width(52f), GUILayout.Height(52f)));
                CardUI.Draw(GUILayoutUtility.GetRect(39f, 52f, GUILayout.Width(39f), GUILayout.Height(52f)), wish.Card, true);
                GUILayout.Space(12f);
                GUILayout.BeginVertical();
                GUILayout.Label($"{wish.Who.Name} möchte {wish.Card.Name} ({Catalog.GameName(wish.Card.Game)}, {CardDatabase.RarityName(wish.Card.Rarity)})", bold);
                int owned = Game.Collection.Count(wish.card);
                Colored($"bis {(wish.dueDay == Game.Day ? "heute" : $"Tag {wish.dueDay}")} · zahlt {Money.Format(wish.price)} · {(owned > 0 ? "liegt im Sammelbuch bereit" : "fehlt dir noch")}",
                    text, owned > 0 ? GoodInk : Muted);
                GUILayout.EndVertical();
                GUILayout.EndHorizontal();
                GUILayout.Space(Gap);
            }
            Heading("Bewertungen");
        }

        // ---------- Statistik ----------

        // Farbpaar geprüft auf Rot-Grün-Sehschwäche und Kontrast auf Weiß.
        static readonly Color IncomeColor = new Color32(0x2a, 0x78, 0xd6, 255), ProfitColor = new Color32(0xeb, 0x68, 0x34, 255);
        static readonly Color GridLine = new Color(0.9f, 0.91f, 0.93f);
        const int ChartDays = 10;

        void DrawStats()
        {
            var days = new List<DayRecord>(Game.History) { Game.TodayRecord };
            if (days.Count > ChartDays) days.RemoveRange(0, days.Count - ChartDays);
            int income = 0, profit = 0, served = 0, unhappy = 0;
            foreach (var day in days)
            {
                income += day.income;
                profit += day.Profit;
                served += day.served;
                unhappy += day.unhappy;
            }

            Heading(days.Count == 1 ? "Heute" : $"Die letzten {days.Count} Tage");
            GUILayout.BeginHorizontal();
            Figure("Einnahmen", Money.Format(income));
            GUILayout.Space(Gap);
            Figure("Gewinn", Money.Format(profit));
            GUILayout.Space(Gap);
            Figure("Verkäufe", served.ToString());
            GUILayout.Space(Gap);
            Figure("Unzufrieden gegangen", unhappy.ToString());
            GUILayout.EndHorizontal();
            GUILayout.Space(Gap);

            GUILayout.BeginVertical(card);
            GUILayout.BeginHorizontal();
            GUILayout.Label("Einnahmen und Gewinn pro Tag", bold);
            GUILayout.FlexibleSpace();
            Legend(IncomeColor, "Einnahmen");
            Legend(ProfitColor, "Gewinn (nach Ware, Möbeln und Lohn)");
            GUILayout.EndHorizontal();
            DrawChart(GUILayoutUtility.GetRect(10f, 210f, GUILayout.ExpandWidth(true)), days);
            GUILayout.EndVertical();
            GUILayout.Space(Gap);
            DrawBestSellers();
        }

        static void Figure(string label, string value)
        {
            GUILayout.BeginVertical(card);
            GUILayout.Label(label, small);
            GUILayout.Label(value, heading);
            GUILayout.EndVertical();
        }

        static void Legend(Color color, string label)
        {
            var mark = GUILayoutUtility.GetRect(12f, 20f, GUILayout.Width(12f), GUILayout.Height(20f));
            UiKit.DrawRect(new Rect(mark.x, mark.y + 6f, 10f, 10f), color);
            GUILayout.Label(label, small);
            GUILayout.Space(10f);
        }

        /// <summary>Runde Schrittweite (1, 2 oder 5 mal Zehnerpotenz), mit der höchstens etwa vier Linien entstehen.</summary>
        static int NiceStep(int range)
        {
            int step = 100;
            int[] factors = { 2, 5, 10 };
            for (int magnitude = 100; ; magnitude *= 10)
                foreach (int factor in factors)
                {
                    if (range <= step * 4 || magnitude >= 10000000) return step;
                    step = magnitude * factor;
                }
        }

        static void DrawChart(Rect area, List<DayRecord> days)
        {
            int high = 100, low = 0;
            foreach (var day in days)
            {
                high = Mathf.Max(high, Mathf.Max(day.income, day.Profit));
                low = Mathf.Min(low, day.Profit);
            }
            int step = NiceStep(high - low);
            int top = Mathf.CeilToInt(high / (float)step) * step, bottom = Mathf.FloorToInt(low / (float)step) * step;

            var plot = new Rect(area.x + 72f, area.y + 8f, area.width - 78f, area.height - 32f);
            float Y(int cents) => plot.yMax - (cents - bottom) / (float)(top - bottom) * plot.height;
            for (int value = bottom; value <= top; value += step)
            {
                UiKit.DrawRect(new Rect(plot.x, Y(value), plot.width, 1f), value == 0 ? Idle : GridLine);
                GUI.Label(new Rect(area.x, Y(value) - 9f, 64f, 18f), Money.Whole(value), axisLabel);
            }

            float slot = plot.width / days.Count;
            float bar = Mathf.Min(24f, slot * 0.3f);
            int hovered = -1;
            for (int i = 0; i < days.Count; i++)
            {
                float middle = plot.x + (i + 0.5f) * slot;
                if (new Rect(plot.x + i * slot, plot.y, slot, area.yMax - plot.y).Contains(Event.current.mousePosition))
                {
                    hovered = i;
                    UiKit.DrawRect(new Rect(plot.x + i * slot, plot.y, slot, plot.height), new Color(0f, 0f, 0f, 0.04f));
                }
                Bar(middle - bar - 1f, bar, Y(0), Y(days[i].income), IncomeColor);
                Bar(middle + 1f, bar, Y(0), Y(days[i].Profit), ProfitColor);
                GUI.Label(new Rect(middle - slot / 2f, plot.yMax + 4f, slot, 18f), days[i].day == Game.Day ? "heute" : $"Tag {days[i].day}", dayLabel);
            }
            if (hovered >= 0) DrawTooltip(plot, plot.x + (hovered + 0.5f) * slot, days[hovered]);
        }

        static void Bar(float x, float width, float zero, float value, Color color)
        {
            if (Mathf.Abs(value - zero) >= 0.5f) UiKit.DrawRect(new Rect(x, Mathf.Min(zero, value), width, Mathf.Abs(value - zero)), color);
        }

        static void DrawTooltip(Rect plot, float x, DayRecord day)
        {
            var box = new Rect(x + 30f, plot.y + 4f, 190f, 92f);
            if (box.xMax > plot.xMax) box.x = x - 30f - box.width;
            Fill(box, Ink);
            string label = $"{(day.day == Game.Day ? "Heute" : $"Tag {day.day}")}\nEinnahmen {Money.Format(day.income)}\nAusgaben {Money.Format(day.expenses)}\nGewinn {Money.Format(day.Profit)}\n{day.served} Verkäufe, {day.unhappy} unzufrieden";
            GUI.Label(new Rect(box.x + 10f, box.y + 6f, box.width - 16f, box.height - 10f), label, tooltip);
        }

        void DrawBestSellers()
        {
            var ranking = new List<(string photo, string name, int count)>();
            foreach (var pair in Game.SoldUnits)
            {
                var product = Catalog.Get(pair.Key);
                ranking.Add((product.SpriteKey, product.Name, pair.Value));
            }
            if (Game.SoldCards > 0) ranking.Add((null, "Einzelkarten", Game.SoldCards));
            ranking.Sort((a, b) => b.count.CompareTo(a.count));

            Heading("Am besten verkauft");
            if (ranking.Count == 0)
            {
                GUILayout.Label("Noch nichts verkauft.", text);
                return;
            }
            GUILayout.BeginVertical(card);
            for (int i = 0; i < Mathf.Min(6, ranking.Count); i++)
            {
                var item = ranking[i];
                var line = GUILayoutUtility.GetRect(10f, 34f, GUILayout.ExpandWidth(true));
                var icon = new Rect(line.x, line.y + 1f, 32f, 32f);
                if (item.photo != null) Photo(icon, item.photo);
                else CardUI.DrawBack(new Rect(icon.x + 5f, icon.y + 2f, 21f, 28f));
                GUI.Label(new Rect(line.x + 42f, line.y + 6f, 190f, 22f), item.name, text);
                float full = line.width - 300f;
                UiKit.DrawRect(new Rect(line.x + 236f, line.y + 10f, Mathf.Max(2f, full * item.count / ranking[0].count), 14f), IncomeColor);
                GUI.Label(new Rect(line.x + 244f + full * item.count / ranking[0].count, line.y + 6f, 56f, 22f), item.count.ToString(), bold);
            }
            GUILayout.EndVertical();
        }

        static GUIStyle bigNumber, axisLabel, dayLabel, tooltip;

        static void EnsureReportStyles()
        {
            bigNumber = TextStyle(34, Ink, FontStyle.Bold);
            axisLabel = TextStyle(12, Muted, alignment: TextAnchor.MiddleRight);
            dayLabel = TextStyle(12, Muted, alignment: TextAnchor.MiddleCenter);
            tooltip = TextStyle(12, Color.white, alignment: TextAnchor.UpperLeft);
        }
    }

    static class RectExtensions
    {
        /// <summary>Größtes Quadrat, unten mittig (für Figurenbilder).</summary>
        public static Rect FitSquare(this Rect rect)
        {
            float size = Mathf.Min(rect.width, rect.height);
            return new Rect(rect.center.x - size / 2f, rect.yMax - size, size, size);
        }

        public static Rect Shrink(this Rect rect, float by) => new Rect(rect.x + by, rect.y + by, rect.width - 2f * by, rect.height - 2f * by);
    }
}
