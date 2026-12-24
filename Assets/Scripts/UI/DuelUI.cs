using UnityEngine;

namespace TwoMoons
{
    /// <summary>Kartenduell am Spieltisch: oben der Gegner, in der Mitte die gespielten Karten, unten die eigene Hand.</summary>
    public class DuelUI : MonoBehaviour
    {
        const float CardWidth = 96f, CardHeight = 128f, Gap = 14f;
        static readonly Color[] TypeColors = { new Color(1f, 0.62f, 0.5f), new Color(0.82f, 0.68f, 1f), new Color(0.6f, 0.82f, 1f) };

        GUIStyle center, centerBig;

        static GameManager Game => GameManager.Instance;

        void OnGUI()
        {
            var duel = Game.Duel;
            if (duel == null || Game.CutscenePlaying) return;
            float width = UiKit.Begin();
            center ??= new GUIStyle(UiKit.Bold) { alignment = TextAnchor.MiddleCenter, wordWrap = false };
            centerBig ??= new GUIStyle(UiKit.Title) { alignment = TextAnchor.MiddleCenter, wordWrap = false };

            DrawHeader(duel, width);
            DrawTable(duel, width);
            if (duel.Over) DrawResult(duel, width);
            else DrawHand(duel, width);
        }

        void DrawHeader(Duel duel, float width)
        {
            var box = new Rect(width / 2f - 260f, 12f, 520f, 74f);
            GUI.Box(box, GUIContent.none, UiKit.Panel);
            GUI.Label(new Rect(box.x, box.y + 6f, box.width, 32f), $"Du  {duel.Points} : {duel.EnemyPoints}  {duel.Guest.Name}", centerBig);
            string line = duel.Over ? "Das Duell ist vorbei"
                : $"Runde {duel.Round + 1} von {Duel.Rounds} · {duel.Guest.Name} spielt gleich: {Duel.TypeName(duel.EnemyNext)}";
            GUI.color = duel.Over ? Color.white : TypeColors[(int)duel.EnemyNext];
            GUI.Label(new Rect(box.x, box.y + 40f, box.width, 24f), line, center);
            GUI.color = Color.white;
        }

        void DrawTable(Duel duel, float width)
        {
            if (duel.Played == null) return;
            // Dazwischen bleibt der Gegner sichtbar.
            const float y = 200f, half = 74f;
            var mine = new Rect(width / 2f - half - CardWidth, y, CardWidth, CardHeight);
            var theirs = new Rect(width / 2f + half, y, CardWidth, CardHeight);
            DrawCard(mine, duel.Played, Duel.TypeOf(duel.EnemyPlayed));
            DrawCard(theirs, duel.EnemyPlayed, Duel.TypeOf(duel.Played));
            int difference = Duel.Total(duel.Played, Duel.TypeOf(duel.EnemyPlayed)) - Duel.Total(duel.EnemyPlayed, Duel.TypeOf(duel.Played));
            var result = new Rect(width / 2f - 150f, y + CardHeight + 28f, 300f, 28f);
            UiKit.DrawRect(result, UiKit.PanelColor);
            GUI.color = difference > 0 ? UiKit.Good : difference < 0 ? UiKit.Bad : Color.white;
            GUI.Label(result, difference > 0 ? "Punkt für dich!" : difference < 0 ? $"Punkt für {duel.Guest.Name}" : "Unentschieden, kein Punkt", center);
            GUI.color = Color.white;
        }

        void DrawHand(Duel duel, float width)
        {
            var panel = new Rect(width / 2f - 300f, UiKit.VirtualHeight - 226f, 600f, 214f);
            GUI.Box(panel, GUIContent.none, UiKit.Panel);
            float x = width / 2f - (duel.Hand.Count * (CardWidth + Gap) - Gap) / 2f;
            // Erst nach der Schleife spielen: Play() nimmt die Karte aus der Hand.
            CardDef chosen = null;
            foreach (var card in duel.Hand)
            {
                var rect = new Rect(x, panel.y + 10f, CardWidth, CardHeight);
                if (rect.Contains(Event.current.mousePosition)) rect.y -= 6f;
                DrawCard(rect, card, duel.EnemyNext);
                if (GUI.Button(rect, GUIContent.none, GUIStyle.none)) chosen = card;
                x += CardWidth + Gap;
            }
            GUI.Label(new Rect(panel.x, panel.yMax - 48f, panel.width, 20f),
                $"Angriff schlägt Magie, Magie schlägt Schild, Schild schlägt Angriff (+{Duel.TypeBonus})", center);
            GUI.Label(new Rect(panel.x, panel.yMax - 26f, panel.width, 20f), "Karte anklicken = ausspielen     [Esc] = aufgeben", center);
            if (chosen == null) return;
            int before = duel.Points;
            duel.Play(chosen);
            SoundManager.Play(duel.Points > before ? Sfx.RareCard : Sfx.CardFlip);
        }

        /// <summary>Karte mit Art und Stärke darunter; ein Vorteil gegen <paramref name="against"/> ist schon eingerechnet.</summary>
        void DrawCard(Rect rect, CardDef card, DuelType against)
        {
            CardUI.Draw(rect, card, true);
            var type = Duel.TypeOf(card);
            bool bonus = Duel.Beats(type, against);
            var label = new Rect(rect.x, rect.yMax + 1f, rect.width, 22f);
            UiKit.DrawRect(label, UiKit.PanelColor);
            GUI.color = TypeColors[(int)type];
            GUI.Label(label, $"{Duel.TypeName(type)} {Duel.Strength(card)}{(bonus ? $" +{Duel.TypeBonus}" : "")}", center);
            GUI.color = Color.white;
        }

        void DrawResult(Duel duel, float width)
        {
            UiKit.BeginWindow(new Rect(width / 2f - 220f, UiKit.VirtualHeight - 196f, 440f, 180f));
            GUILayout.Label(duel.Won ? "Gewonnen!" : duel.Points == duel.EnemyPoints ? "Unentschieden" : "Verloren", UiKit.Title);
            GUILayout.Label(duel.Won
                ? $"{duel.Guest.Name} schenkt dir eine Karte."
                : $"{duel.Guest.Name} hatte Spaß. Deine Karten behältst du natürlich.", UiKit.Text);
            GUILayout.FlexibleSpace();
            if (UiKit.Button("Weiter [Esc]", GUILayout.Height(36f))) Game.EndDuel();
            UiKit.EndWindow();
        }
    }
}
