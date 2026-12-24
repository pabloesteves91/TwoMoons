using System.Collections.Generic;
using UnityEngine;

namespace TwoMoons
{
    public enum DuelType { Attack, Magic, Shield }

    /// <summary>
    /// Kartenduell am Spieltisch: fünf Runden mit je einer Karte. Angriff schlägt Magie, Magie schlägt Schild, Schild schlägt Angriff (+3).
    /// Die Art der nächsten Gegnerkarte sieht man vorher, ihre Stärke nicht.
    /// </summary>
    public class Duel
    {
        public const int Rounds = 5;
        public const int TypeBonus = 3;
        /// <summary>Aus so vielen der stärksten Karten wird die Hand gezogen – sonst wäre jedes Duell gleich.</summary>
        const int DeckSize = 10;

        public readonly Customer Guest;
        public readonly Vector2Int Table;
        public readonly List<CardDef> Hand;
        readonly List<CardDef> enemy;

        public int Points { get; private set; }
        public int EnemyPoints { get; private set; }
        public int Round { get; private set; }
        /// <summary>Die beiden zuletzt gespielten Karten, null bis zum Ausspielen.</summary>
        public CardDef Played { get; private set; }
        public CardDef EnemyPlayed { get; private set; }

        public bool Over => Round >= Rounds;
        public DuelType EnemyNext => TypeOf(enemy[Round]);
        public bool Won => Points > EnemyPoints;

        Duel(Customer guest, Vector2Int table, List<CardDef> hand, List<CardDef> enemy)
        {
            Guest = guest;
            Table = table;
            Hand = hand;
            this.enemy = enemy;
        }

        static List<CardDef> Owned(Collection collection)
        {
            var owned = new List<CardDef>();
            foreach (var card in CardDatabase.All) if (collection.Count(card.Id) > 0) owned.Add(card);
            return owned;
        }

        public static bool CanPlay(Collection collection) => Owned(collection).Count >= Rounds;

        /// <summary>Nur aufrufen, wenn <see cref="CanPlay"/> stimmt.</summary>
        public static Duel Create(Customer guest, Vector2Int table, Collection collection, int level)
        {
            var owned = Owned(collection);
            Shuffle(owned);
            owned.Sort((a, b) => Strength(b).CompareTo(Strength(a)));
            if (owned.Count > DeckSize) owned.RemoveRange(DeckSize, owned.Count - DeckSize);
            Shuffle(owned);
            var hand = owned.GetRange(0, Rounds);
            return new Duel(guest, table, hand, EnemyDeck(hand, level));
        }

        /// <summary>
        /// Zu jeder eigenen Karte eine gleich seltene, manchmal eine Stufe besser (mit dem Level öfter).
        /// So bleibt es mit jeder Sammlung spannend: Wer auf die Arten achtet, gewinnt etwa zwei von drei Duellen.
        /// </summary>
        static List<CardDef> EnemyDeck(List<CardDef> hand, int level)
        {
            var deck = new List<CardDef>();
            while (deck.Count < Rounds)
            {
                var rarity = hand[deck.Count].Rarity;
                if (rarity != Rarity.Ultra && Random.value < 0.25f + 0.05f * level) rarity++;
                var card = CardDatabase.All[Random.Range(0, CardDatabase.All.Count)];
                if (card.Rarity == rarity && !deck.Contains(card)) deck.Add(card);
            }
            return deck;
        }

        static void Shuffle(List<CardDef> cards)
        {
            for (int i = cards.Count - 1; i > 0; i--)
            {
                int j = Random.Range(0, i + 1);
                (cards[i], cards[j]) = (cards[j], cards[i]);
            }
        }

        public static DuelType TypeOf(CardDef card) => (DuelType)(card.Number % 3);

        public static string TypeName(DuelType type) => type == DuelType.Attack ? "Angriff" : type == DuelType.Magic ? "Magie" : "Schild";

        /// <summary>Gewöhnlich 2–4, Selten 5–6, Ultra-Selten 8.</summary>
        public static int Strength(CardDef card) =>
            card.Rarity == Rarity.Ultra ? 8 : card.Rarity == Rarity.Rare ? 5 + card.Number % 2 : 2 + card.Number / 3 % 3;

        public static bool Beats(DuelType a, DuelType b) => ((int)a + 1) % 3 == (int)b;

        public static int Total(CardDef card, DuelType against) => Strength(card) + (Beats(TypeOf(card), against) ? TypeBonus : 0);

        public void Play(CardDef card)
        {
            if (Over || !Hand.Remove(card)) return;
            Played = card;
            EnemyPlayed = enemy[Round];
            Round++;
            int mine = Total(Played, TypeOf(EnemyPlayed)), theirs = Total(EnemyPlayed, TypeOf(Played));
            if (mine > theirs) Points++;
            else if (theirs > mine) EnemyPoints++;
        }
    }
}
