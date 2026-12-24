using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace TwoMoons
{
    [Serializable]
    public class SavedShelf
    {
        public int x, y;
        public int stock;
        public int product = -1;
        /// <summary>0 = Regal für Packs, 1 = Zubehör-Ständer.</summary>
        public int category;
        /// <summary>Gemischtes Druck-Regal: alle Sorten (type = Ware, count = Stück).</summary>
        public List<SavedCount> mixed = new List<SavedCount>();
    }

    [Serializable]
    public class SavedBox
    {
        public int x, y;
        public int product;
        public int amount;
        public bool single;
    }

    [Serializable]
    public class SavedCell
    {
        public int x, y;
    }

    [Serializable]
    public class SavedMess
    {
        public int x, y, kind;
    }

    [Serializable]
    public class SavedCard
    {
        public int card;
        public int count;
    }

    [Serializable]
    public class SavedShowcase
    {
        public int x, y;
        public int[] cards;
        public int[] prices;
        public int[] grades;
        public bool premium;
    }

    [Serializable]
    public class SavedBin
    {
        public int x, y;
        public int fill;
    }

    [Serializable]
    public class SavedGrader
    {
        public int x, y;
        public int card = -1;
        public float progress;
    }

    [Serializable]
    public class SavedCount
    {
        public int type;
        public int count;
    }

    /// <summary>Ein Tag in der Statistik (Computer → Statistik).</summary>
    [Serializable]
    public class DayRecord
    {
        public int day, income, expenses, served, unhappy;

        public int Profit => income - expenses;
    }

    [Serializable]
    public class SavedPackage
    {
        public int x, y;
        public List<SavedCount> contents = new List<SavedCount>();
    }

    [Serializable]
    public class SavedTournamentPlayer
    {
        public string name;
        public string sprite;
        public int x, y;
    }

    [Serializable]
    public class SavedTournament
    {
        public int nextDay;
        public int[] prizes = new int[4];
        public int bonusCard = -1;
        public int held;
        /// <summary>Laufendes Turnier (TournamentManager.State), damit es nach dem Laden weitergeht.</summary>
        public int state;
        public int expectedPlayers;
        public int spawnedEntrants;
        public float ceremonyTimer;
        public List<SavedTournamentPlayer> players = new List<SavedTournamentPlayer>();
    }

    [Serializable]
    public class SavedPrinter
    {
        public int x, y;
        public int filament;
        public int model = -1;
        public float progress;
        public bool jammed;
    }

    [Serializable]
    public class SavedDeco
    {
        public int type;
        public int x, y;
    }

    [Serializable]
    public class SavedPrice
    {
        public int product;
        public int cents;
    }

    /// <summary>Alles, was in einem Speicherplatz steht. Wird als JSON gespeichert.</summary>
    [Serializable]
    public class SaveData
    {
        public int version = 1;
        public string playerName;
        public int figure;
        public int day;
        public int money;
        public int reputation;
        public int storeLevel = 1;
        public int xp;
        /// <summary>Nur noch zum Laden älterer Spielstände, neu: <see cref="toPlace"/>.</summary>
        public int shelvesToPlace;
        public int showcasesToPlace;
        /// <summary>Tagesphase (GamePhase) und Sekunden seit Ladenöffnung.</summary>
        public int phase;
        public float dayTime;
        public int dayEvent;
        public int influencerMinute = -1;
        /// <summary>Tagesaktionen: Rabatt pro Warengruppe (card = Kategorie, count = Prozent), Flyer, „3 für 2“.</summary>
        public List<SavedCard> promoDiscounts = new List<SavedCard>();
        public bool promoFlyer;
        public bool promoBundle;
        /// <summary>Überfall: geplante Uhrzeit heute, letzter Überfall-Tag, Rückgabe der Polizei am nächsten Morgen.</summary>
        public int robberyMinute = -1;
        public int lastRobberyDay = -100;
        public int robberyRefundCents;
        public int robberyRefundProduct = -1;
        public int robberyRefundCount;
        public bool policeOnSite;
        public bool robberyCleanupTomorrow;
        public bool robberyCleanupPending;
        public List<int> upgrades = new List<int>();
        public List<AuctionLot> auctionLots = new List<AuctionLot>();
        /// <summary>Liegengebliebene Überfall-Spuren (x, y = Feld, kind = RobberyMess.Kind).</summary>
        public List<SavedMess> robberyMess = new List<SavedMess>();
        public DayStats today;
        public int chapter = 1;
        public int[] questProgress;
        public List<SavedPrice> prices = new List<SavedPrice>();
        public List<SavedShelf> shelves = new List<SavedShelf>();
        public List<SavedBox> boxes = new List<SavedBox>();
        public List<SavedCell> dirt = new List<SavedCell>();
        public List<SavedCard> cards = new List<SavedCard>();
        public List<SavedShowcase> showcases = new List<SavedShowcase>();
        public List<SavedCount> toPlace = new List<SavedCount>();
        public List<SavedDeco> decos = new List<SavedDeco>();
        public List<string> seenStories = new List<string>();
        public SavedPackage package;
        public SavedTournament tournament;
        /// <summary>Rolle des Mitarbeiters (Employee.Role), -1 = keiner.</summary>
        public int employee = -1;
        public List<SavedPrinter> printers = new List<SavedPrinter>();
        /// <summary>Zweiter Raum gebaut (Level 5).</summary>
        public bool expanded;
        public List<Slab> slabs = new List<Slab>();
        /// <summary>Beste Note pro Karte (count = Note), fürs Sammelbuch.</summary>
        public List<SavedCard> bestGrades = new List<SavedCard>();
        /// <summary>Wie oft das Sammelbuch schon komplett war und verkauft wurde.</summary>
        public int completedBooks;
        public List<SavedGrader> graders = new List<SavedGrader>();
        public List<int> skills = new List<int>();
        public List<SavedBin> bins = new List<SavedBin>();
        /// <summary>Liegengelassener Müll auf Tischen (fill = Anzahl).</summary>
        public List<SavedBin> tableTrash = new List<SavedBin>();
        /// <summary>Lagerraum gebaut, und was drin ist (type = Ware, count = Stück).</summary>
        public bool storageBuilt;
        /// <summary>Vom Mitarbeiter angekaufte Karten, die noch in die Vitrine sollen.</summary>
        public List<int> staffCards = new List<int>();
        public List<SavedCount> storage = new List<SavedCount>();
        public List<Review> reviews = new List<Review>();
        /// <summary>Abgeschlossene Tage für die Statistik, der letzte zuletzt.</summary>
        public List<DayRecord> history = new List<DayRecord>();
        /// <summary>Verkaufte Stück pro Ware (type = Ware) und verkaufte Einzelkarten.</summary>
        public List<SavedCount> sold = new List<SavedCount>();
        public int cardsSold;
        /// <summary>Stammkunden: versprochene Karten, erfüllte Wünsche und wer heute wann kommt.</summary>
        public List<Wish> wishes = new List<Wish>();
        public int[] fulfilledWishes;
        public int regularVisitor = -1;
        public int regularMinute = -1;
        public int catPettedDay;
        public List<Listing> onlineListings = new List<Listing>();
        public long savedAtTicks;

        public DateTime SavedAt => new DateTime(savedAtTicks);
    }

    /// <summary>
    /// Drei Speicherplätze. Auf dem Computer als Datei im Benutzerordner (Application.persistentDataPath).
    /// Im Browser im localStorage: Der hängt nur an der Domain, nicht am Pfad – so überleben Spielstände
    /// ein neues Hochladen auf itch.io (PlayerPrefs gingen dabei verloren, sie dienen nur noch als Rückfall).
    /// </summary>
    public static class SaveSystem
    {
        public const int SlotCount = 3;

        static bool InBrowser => Application.platform == RuntimePlatform.WebGLPlayer;

        static string PathFor(int slot) => Path.Combine(Application.persistentDataPath, $"spielstand_{slot + 1}.json");

        static string KeyFor(int slot) => $"TwoMoons.Spielstand{slot + 1}";

#if UNITY_WEBGL && !UNITY_EDITOR
        [System.Runtime.InteropServices.DllImport("__Internal")] static extern int BrowserStorage_Set(string key, string value);
        [System.Runtime.InteropServices.DllImport("__Internal")] static extern string BrowserStorage_Get(string key);
        [System.Runtime.InteropServices.DllImport("__Internal")] static extern int BrowserStorage_Has(string key);
        [System.Runtime.InteropServices.DllImport("__Internal")] static extern void BrowserStorage_Remove(string key);
#else
        static int BrowserStorage_Set(string key, string value) => 0;
        static string BrowserStorage_Get(string key) => null;
        static int BrowserStorage_Has(string key) => 0;
        static void BrowserStorage_Remove(string key) { }
#endif

        public static bool Exists(int slot)
        {
            if (!InBrowser) return File.Exists(PathFor(slot));
            return BrowserStorage_Has(KeyFor(slot)) == 1 || PlayerPrefs.HasKey(KeyFor(slot));
        }

        public static SaveData Load(int slot)
        {
            if (!Exists(slot)) return null;
            try
            {
                string json;
                if (InBrowser)
                {
                    json = BrowserStorage_Get(KeyFor(slot));
                    if (string.IsNullOrEmpty(json)) json = PlayerPrefs.GetString(KeyFor(slot));
                }
                else json = File.ReadAllText(PathFor(slot));
                return JsonUtility.FromJson<SaveData>(json);
            }
            catch (Exception e)
            {
                Debug.LogWarning($"Spielstand {slot + 1} konnte nicht gelesen werden: {e.Message}");
                return null;
            }
        }

        public static void Save(int slot, SaveData data)
        {
            data.savedAtTicks = DateTime.Now.Ticks;
            if (InBrowser)
            {
                // Kompakt speichern: Alle itch.io-Spiele teilen sich den Speicherplatz der Domain.
                string json = JsonUtility.ToJson(data, false);
                if (BrowserStorage_Set(KeyFor(slot), json) == 0)
                    Debug.LogWarning("localStorage nicht verfügbar – Spielstand nur in PlayerPrefs.");
                PlayerPrefs.SetString(KeyFor(slot), json);
                PlayerPrefs.Save();
            }
            else
            {
                File.WriteAllText(PathFor(slot), JsonUtility.ToJson(data, true));
            }
        }

        public static void Delete(int slot)
        {
            if (InBrowser)
            {
                BrowserStorage_Remove(KeyFor(slot));
                PlayerPrefs.DeleteKey(KeyFor(slot));
                PlayerPrefs.Save();
            }
            else if (Exists(slot))
            {
                File.Delete(PathFor(slot));
            }
        }

        /// <summary>Der zuletzt gespeicherte Platz, oder -1 wenn es keinen gibt.</summary>
        public static int LatestSlot()
        {
            int latest = -1;
            long latestTicks = 0;
            for (int slot = 0; slot < SlotCount; slot++)
            {
                var data = Load(slot);
                if (data == null || data.savedAtTicks <= latestTicks) continue;
                latest = slot;
                latestTicks = data.savedAtTicks;
            }
            return latest;
        }
    }
}
