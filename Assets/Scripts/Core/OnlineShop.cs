using System;
using System.Collections.Generic;
using UnityEngine;

namespace TwoMoons
{
    [Serializable]
    public class Listing
    {
        public int card, price;
        public OnlineShop.State state;
        /// <summary>Bis zum Ende dieses Tages muss die Bestellung eingepackt sein.</summary>
        public int dueDay;
        public string buyer;

        public CardDef Card => CardDatabase.Get(card);
    }

    /// <summary>
    /// Online-Shop für Karten aus dem Sammelbuch: am Computer einstellen, Bestellungen am Pack-Tisch einpacken
    /// und das Päckchen in den Briefkasten vor der Tür werfen. Erst dann gibt es Geld.
    /// </summary>
    public class OnlineShop
    {
        public enum State { Offered, Ordered, Packed }

        public const int MinLevel = 2, MaxListings = 6;
        /// <summary>Preisspanne im Verhältnis zum Marktwert.</summary>
        public const float MinRatio = 0.8f, MaxRatio = 1.6f;
        /// <summary>So viele Bestellungen kommen pro Tag und Angebot im Schnitt, wenn der Preis dem Marktwert entspricht.</summary>
        const float OrdersPerDay = 1.2f;

        public readonly List<Listing> Listings = new List<Listing>();

        static GameManager Game => GameManager.Instance;

        public Listing NextToPack => Listings.Find(l => l.state == State.Ordered);

        /// <summary>Kaufchance je nach Preis: 1 beim Marktwert, 0 ab dem 1,6-Fachen, etwas mehr bei Schnäppchen.</summary>
        public static float Demand(int price, int value) => Mathf.Clamp((MaxRatio - price / (float)value) / (MaxRatio - 1f), 0f, 1.33f);

        /// <summary>Karte aus dem Sammelbuch nehmen und anbieten.</summary>
        public bool Offer(CardDef card)
        {
            if (Listings.Count >= MaxListings || !Game.Collection.Remove(card.Id)) return false;
            Listings.Add(new Listing { card = card.Id, price = card.Value });
            return true;
        }

        public void Withdraw(Listing listing)
        {
            if (listing.state != State.Offered || !Listings.Remove(listing)) return;
            Game.Collection.Add(listing.card);
        }

        /// <summary>Während der Laden offen ist: ab und zu bestellt jemand.</summary>
        public void Tick(float seconds)
        {
            foreach (var listing in Listings)
            {
                if (listing.state != State.Offered) continue;
                float chance = OrdersPerDay * Demand(listing.price, listing.Card.Value) * seconds / GameManager.DayLengthSeconds;
                if (UnityEngine.Random.value >= chance) continue;
                listing.state = State.Ordered;
                listing.buyer = Reviews.RandomName();
                listing.dueDay = Game.Day + 1;
                SoundManager.Play(Sfx.Quest);
                Game.ShowToast($"Online-Bestellung! {listing.buyer} möchte {listing.Card.Name} für {Money.Format(listing.price)}. Am Pack-Tisch einpacken.", 6f);
            }
        }

        public void Pack(Listing listing, PlayerController player)
        {
            listing.state = State.Packed;
            player.PickUp(WorldFactory.SpawnSingle(ShopGrid.PackTableCell, Catalog.Parcel));
        }

        /// <summary>Päckchen im Briefkasten: jetzt kommt das Geld.</summary>
        public void Ship()
        {
            var listing = Listings.Find(l => l.state == State.Packed);
            if (listing == null) return;
            Listings.Remove(listing);
            Game.RegisterCardSale(listing.Card, listing.price, 0);
            Game.ChangeReputation(1);
            if (UnityEngine.Random.value < 0.5f)
                Game.Reviews.Add(listing.buyer, 5, $"{listing.Card.Name} kam schnell und gut verpackt an.", Game.Day);
        }

        public void OnNewDay(int day)
        {
            // Ist ein Päckchen verschwunden, muss die Bestellung noch einmal eingepackt werden.
            int parcels = DeliveryBox.Existing.FindAll(b => b.Product == Catalog.Parcel).Count;
            foreach (var listing in Listings)
                if (listing.state == State.Packed && parcels-- <= 0)
                {
                    listing.state = State.Ordered;
                    listing.dueDay = day;
                }

            foreach (var late in Listings.FindAll(l => l.state == State.Ordered && l.dueDay < day))
            {
                Listings.Remove(late);
                Game.Collection.Add(late.card);
                Game.ChangeReputation(-2);
                Game.Reviews.Unhappy(late.buyer, Complaint.NotShipped, day, always: true);
                Game.ShowToast($"{late.buyer} hat die Bestellung storniert: {late.Card.Name} wurde nicht verschickt. Ruf −2", 6f);
            }
        }
    }
}
