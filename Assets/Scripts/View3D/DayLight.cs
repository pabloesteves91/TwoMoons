using UnityEngine;

namespace TwoMoons
{
    /// <summary>Sonne und Umgebungslicht folgen der Uhrzeit: morgens kühl, mittags hell, abends orange, nach Ladenschluss dunkel.</summary>
    public class DayLight : MonoBehaviour
    {
        struct Mood
        {
            public float Hour, Intensity;
            public Color Sun, Ambient, Sky;
        }

        static readonly Mood[] Moods =
        {
            new Mood { Hour = 8f, Intensity = 0.95f, Sun = new Color(1f, 0.9f, 0.8f), Ambient = new Color(0.56f, 0.59f, 0.74f), Sky = new Color(0.72f, 0.82f, 0.93f) },
            new Mood { Hour = 11f, Intensity = 1.15f, Sun = new Color(1f, 0.93f, 0.82f), Ambient = new Color(0.62f, 0.6f, 0.7f), Sky = new Color(0.55f, 0.77f, 0.95f) },
            new Mood { Hour = 14.5f, Intensity = 1.15f, Sun = new Color(1f, 0.93f, 0.82f), Ambient = new Color(0.62f, 0.6f, 0.7f), Sky = new Color(0.55f, 0.77f, 0.95f) },
            new Mood { Hour = 17f, Intensity = 1.05f, Sun = new Color(1f, 0.68f, 0.4f), Ambient = new Color(0.58f, 0.5f, 0.58f), Sky = new Color(0.98f, 0.66f, 0.45f) },
            new Mood { Hour = 18f, Intensity = 0.7f, Sun = new Color(0.95f, 0.56f, 0.45f), Ambient = new Color(0.5f, 0.44f, 0.58f), Sky = new Color(0.55f, 0.36f, 0.52f) },
            new Mood { Hour = 20f, Intensity = 0.35f, Sun = new Color(0.6f, 0.65f, 1f), Ambient = new Color(0.44f, 0.42f, 0.6f), Sky = new Color(0.12f, 0.12f, 0.28f) },
        };

        const float MenuHour = 12f, NightHour = 20f;

        /// <summary>Wie hell Neon-Schild und Lichterkette leuchten: 0 = heller Tag, 1 = Abend.</summary>
        public static float Lamps { get; private set; }
        public static Color Sky { get; private set; } = Moods[1].Sky;

        Light sun;
        float hour = MenuHour;

        void Awake() => sun = GetComponent<Light>();

        void Update()
        {
            var game = GameManager.Instance;
            if (game == null) return;
            float target = game.Phase == GamePhase.MainMenu ? MenuHour : game.Phase == GamePhase.Summary ? NightHour : game.ClockMinutes / 60f;
            // Abends sanft weiter; am nächsten Morgen (oder nach dem Laden) direkt springen.
            hour = target < hour || target - hour > 4f ? target : Mathf.MoveTowards(hour, target, Time.unscaledDeltaTime);
            Apply(hour, RainView.Raining);
        }

        void Apply(float time, bool rain)
        {
            int next = 1;
            while (next < Moods.Length - 1 && Moods[next].Hour < time) next++;
            var a = Moods[next - 1];
            var b = Moods[next];
            float t = Mathf.InverseLerp(a.Hour, b.Hour, time);
            float grey = rain ? 0.6f : 0f;
            sun.color = Color.Lerp(Color.Lerp(a.Sun, b.Sun, t), new Color(0.8f, 0.86f, 1f), grey);
            sun.intensity = Mathf.Lerp(a.Intensity, b.Intensity, t) * (rain ? 0.6f : 1f);
            RenderSettings.ambientLight = Color.Lerp(a.Ambient, b.Ambient, t) * (rain ? 0.92f : 1f);
            Sky = Color.Lerp(Color.Lerp(a.Sky, b.Sky, t), new Color(0.5f, 0.55f, 0.62f), grey);
            Lamps = Mathf.Max(Mathf.InverseLerp(15f, 18f, time), rain ? 0.5f : 0f);
        }
    }
}
