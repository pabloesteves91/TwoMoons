using System;
using System.Collections.Generic;
using UnityEngine;

namespace TwoMoons
{
    [Serializable]
    public class Wish
    {
        public int regular, card, price, dueDay;

        public CardDef Card => CardDatabase.Get(card);
        public Regular Who => Regulars.All[regular];
    }

    public class Regular
    {
        /// <summary>Name und Figur (guestNN.fbx und Bild in Figures).</summary>
        public string Name, Guest, Hello;
    }

    /// <summary>Stammkunden mit Namen: Sie wünschen sich eine bestimmte Karte und kommen dafür wieder.</summary>
    public class Regulars
    {
        public const int MinLevel = 2;
        const int MaxWishes = 3;

        /// <summary>Neue hinten anhängen – die Nummern stehen in Spielständen.</summary>
        public static readonly Regular[] All =
        {
            new Regular { Name = "Mia", Guest = "guest03", Hello = "Hallöchen! Mein Sammelbuch hat noch eine Lücke." },
            new Regular { Name = "Herr Brandt", Guest = "guest09", Hello = "Guten Tag! Mein Enkel hat bald Geburtstag." },
            new Regular { Name = "Ole", Guest = "guest07", Hello = "Hey! Für mein Deck fehlt mir genau eine Karte." },
            new Regular { Name = "Romy", Guest = "guest10", Hello = "Hi, ich bin's wieder! Ich suche etwas Bestimmtes." },
            new Regular { Name = "Wanda", Guest = "guest12", Hello = "Na, wie läuft der Laden? Ich hätte da eine Bitte." },
        };

        /// <summary>Versprochene Karten.</summary>
        public readonly List<Wish> Wishes = new List<Wish>();
        /// <summary>Wie viele Wünsche man wem schon erfüllt hat; gute Freunde zahlen mehr.</summary>
        public readonly int[] Fulfilled = new int[All.Length];
        /// <summary>Wer heute wann vorbeikommt (-1 = niemand mehr).</summary>
        public int Visitor = -1, VisitMinute = -1;

        static GameManager Game => GameManager.Instance;

        public Wish WishOf(int regular) => Wishes.Find(w => w.regular == regular);

        public void OnNewDay(int day)
        {
            foreach (var late in Wishes.FindAll(w => w.dueDay < day))
            {
                Wishes.Remove(late);
                Game.ChangeReputation(-2);
                Game.ShowToast($"{late.Who.Name} hat vergeblich auf {late.Card.Name} gewartet. Ruf −2", 5f);
            }

            Visitor = VisitMinute = -1;
            if (Game.StoreLevel < MinLevel) return;
            // Wer heute dran ist, kommt sicher; sonst jemand, dessen Karte schon da ist; sonst ein neuer Wunsch.
            var due = Wishes.Find(w => w.dueDay == day) ?? Wishes.Find(w => Game.Collection.Count(w.card) > 0);
            if (due != null) Visitor = due.regular;
            else if (Wishes.Count < MaxWishes && UnityEngine.Random.value < 0.6f)
            {
                var free = new List<int>();
                for (int i = 0; i < All.Length; i++) if (WishOf(i) == null) free.Add(i);
                Visitor = free[UnityEngine.Random.Range(0, free.Count)];
            }
            if (Visitor < 0) return;
            VisitMinute = UnityEngine.Random.Range(10 * 60, 16 * 60);
            if (due != null) Game.ShowToast($"{due.Who.Name} kommt heute wegen {due.Card.Name} vorbei.", 6f);
        }

        public void Load(SaveData data)
        {
            Wishes.AddRange(data.wishes.FindAll(w => w.regular >= 0 && w.regular < All.Length && w.Card != null));
            if (data.fulfilledWishes != null)
                for (int i = 0; i < Fulfilled.Length && i < data.fulfilledWishes.Length; i++) Fulfilled[i] = data.fulfilledWishes[i];
            Visitor = data.regularVisitor < All.Length ? data.regularVisitor : -1;
            VisitMinute = data.regularMinute;
        }

        public void Save(SaveData data)
        {
            data.wishes.AddRange(Wishes);
            data.fulfilledWishes = Fulfilled;
            data.regularVisitor = Visitor;
            data.regularMinute = VisitMinute;
        }

        /// <summary>Neuer Wunsch, noch nicht versprochen: eine Karte aus einem Spiel, das es schon im Laden gibt.</summary>
        public Wish CreateWish(int regular)
        {
            var options = new List<CardDef>();
            float roll = UnityEngine.Random.value;
            var rarity = roll < 0.45f ? Rarity.Common : roll < 0.85f ? Rarity.Rare : Rarity.Ultra;
            foreach (var card in CardDatabase.All)
                if (card.Rarity == rarity && (int)card.Game < Game.StoreLevel && !Wishes.Exists(w => w.card == card.Id)) options.Add(card);
            var wanted = options[UnityEngine.Random.Range(0, options.Count)];
            int due = Game.Day + (rarity == Rarity.Ultra ? 5 : 3);
            // Pro Tag kommt nur einer vorbei, also zwei nie am selben Tag fällig.
            while (Wishes.Exists(w => w.dueDay == due)) due++;
            return new Wish { regular = regular, card = wanted.Id, price = PriceFor(wanted.Value, Fulfilled[regular]), dueDay = due };
        }

        /// <summary>Anderthalbfacher Marktwert, 10 % mehr je erfülltem Wunsch (höchstens +50 %), mindestens 3 € über dem Wert.</summary>
        public static int PriceFor(int value, int fulfilled) =>
            Mathf.RoundToInt(Mathf.Max(value * (1.5f + 0.1f * Mathf.Min(5, fulfilled)), value + 300) / 50f) * 50;

        /// <summary>Karte aus dem Sammelbuch übergeben.</summary>
        public bool Fulfill(Wish wish)
        {
            if (!Game.Collection.Remove(wish.card)) return false;
            Wishes.Remove(wish);
            Fulfilled[wish.regular]++;
            Game.RegisterCardSale(wish.Card, wish.price, 0);
            Game.ChangeReputation(5);
            Game.ShowToast($"{wish.Who.Name} strahlt: „Genau die habe ich gesucht!“ Ruf +5", 5f);
            return true;
        }
    }
}
