using System;
using System.Collections.Generic;

namespace TwoMoons
{
    /// <summary>Worüber sich Kunden beschweren. Neue Gründe hinten anhängen – die Nummern stehen in Spielständen.</summary>
    public enum Complaint { None = -1, Empty, Waited, Expensive, Crowded, Blocked, Dirty, NotShipped }

    [Serializable]
    public class Review
    {
        public string name, text;
        public int stars, day;
        public int complaint = -1;
    }

    /// <summary>Kundenbewertungen im Internet (Computer → Kritik). Sie entstehen aus dem, was im Laden wirklich passiert ist.</summary>
    public class Reviews
    {
        const int Max = 40;
        /// <summary>So viele Kunden schreiben überhaupt etwas.</summary>
        const float HappyChance = 0.3f, UnhappyChance = 0.5f;

        public static readonly string[] Names =
        {
            "Lena", "Jonas", "Emre", "Sofia", "Noah", "Aylin", "Tim", "Clara", "Luca", "Hannah", "Milan", "Nora", "Ben", "Yuki", "Pia", "Omar",
            "Greta", "Finn", "Zoe", "David",
        };

        static readonly string[][] BadTexts =
        {
            new[] { "Das Regal war leer. Wofür fahre ich da hin?", "Nichts mehr da gewesen. Bitte öfter auffüllen!" },
            new[] { "Ewig an der Kasse gestanden, dann bin ich gegangen.", "Zu lange gewartet. Da muss mehr Tempo rein." },
            new[] { "Viel zu teuer! Woanders zahle ich weniger.", "Schöner Laden, aber die Preise … nein danke." },
            new[] { "Die Schlange ging bis zur Tür. Keine Chance.", "Völlig überlaufen, ich kam gar nicht dran." },
            new[] { "Man kommt vor lauter Möbeln nicht ans Regal.", "Alles zugestellt. Bitte mal umräumen!" },
            new[] { "Nett, aber es klebt überall auf dem Boden.", "Gute Auswahl, nur putzen könnte mal jemand." },
            new[] { "Online bestellt und nie etwas bekommen!", "Mein Päckchen kam nicht. Sehr ärgerlich." },
        };

        static readonly string[] Tips =
        {
            "Regale und Vitrinen öfter auffüllen.", "Schneller kassieren oder jemanden an die Kasse stellen.",
            "Preise näher am Marktwert halten.", "Schneller kassieren, damit die Schlange kurz bleibt.",
            "Wege zu Regalen und Vitrinen frei halten.", "Flecken gleich wegwischen.", "Online-Bestellungen bis zum nächsten Tag verschicken.",
        };

        /// <summary>Neueste zuerst.</summary>
        public readonly List<Review> All = new List<Review>();

        public float Average
        {
            get
            {
                if (All.Count == 0) return 0f;
                float sum = 0f;
                foreach (var review in All) sum += review.stars;
                return sum / All.Count;
            }
        }

        /// <summary>Tipp zur häufigsten Beschwerde, null wenn sich keiner beschwert.</summary>
        public string Tip
        {
            get
            {
                var counts = new int[Tips.Length];
                int best = -1;
                foreach (var review in All)
                {
                    int i = review.complaint;
                    if (i < 0 || i >= counts.Length) continue;
                    counts[i]++;
                    if (best < 0 || counts[i] > counts[best]) best = i;
                }
                return best < 0 ? null : Tips[best];
            }
        }

        static T Pick<T>(T[] options) => options[UnityEngine.Random.Range(0, options.Length)];

        public static string RandomName() => Pick(Names);

        public void Unhappy(string name, Complaint why, int day, bool always = false)
        {
            if (!always && UnityEngine.Random.value > UnhappyChance) return;
            Add(name, UnityEngine.Random.value < 0.5f ? 1 : 2, Pick(BadTexts[(int)why]), day, why);
        }

        public void Happy(string name, string bought, bool bargain, bool waited, int dirt, int coziness, int day, bool always = false)
        {
            if (!always && UnityEngine.Random.value > HappyChance) return;
            if (waited) Add(name, 3, "Hat geklappt, aber die Wartezeit an der Kasse war lang.", day, Complaint.Waited);
            else if (dirt >= 3) Add(name, 3, Pick(BadTexts[(int)Complaint.Dirty]), day, Complaint.Dirty);
            else if (bargain) Add(name, 5, bought != null ? $"{bought} zum Schnäppchenpreis, ich komme wieder!" : "Super Preise, ich komme wieder!", day);
            else if (coziness >= 10 && UnityEngine.Random.value < 0.5f) Add(name, 5, "So ein gemütlicher Laden, hier bleibt man gern länger.", day);
            else Add(name, UnityEngine.Random.value < 0.5f ? 4 : 5, bought != null ? $"{bought} gekauft, alles bestens." : "Nett bedient worden, gerne wieder.", day);
        }

        public void Add(string name, int stars, string text, int day, Complaint why = Complaint.None)
        {
            All.Insert(0, new Review { name = name, stars = stars, text = text, day = day, complaint = (int)why });
            if (All.Count > Max) All.RemoveAt(Max);
        }
    }
}
