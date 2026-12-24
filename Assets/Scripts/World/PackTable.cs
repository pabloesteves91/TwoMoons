namespace TwoMoons
{
    /// <summary>Tisch hinter der Theke: Hier öffnet man Packs aus dem eigenen Lager und packt Online-Bestellungen ein.</summary>
    public class PackTable : Interactable
    {
        static Listing Order => GameManager.Instance.Online.NextToPack;

        public override string GetPrompt(PlayerController player)
        {
            var carried = player.Carried;
            if (carried == null && Order != null) return $"Online-Bestellung einpacken: {Order.Card.Name} für {Order.buyer}";
            if (carried == null) return "Pack-Tisch – nimm einen Booster aus dem Regal und bring ihn her";
            if (carried.Product.Category == ProductCategory.Promo) return "Turnier-Packs gehören zum Turnier-Counter";
            if (carried.Product.Category == ProductCategory.Supply) return "Filament gehört in den 3D-Drucker";
            if (carried.Product.Category == ProductCategory.Mail) return "Päckchen gehören in den Briefkasten vor der Tür";
            if (carried.Product.Category != ProductCategory.Pack) return "Hier werden nur Boosterpacks geöffnet";
            if (!carried.IsSingle) return "Erst einräumen – geöffnet werden Booster aus dem Regal";
            return $"{carried.Product.Name} öffnen (Einkaufspreis {Money.Format(carried.Product.BuyPrice)})";
        }

        public override bool CanInteract(PlayerController player) =>
            player.Carried == null ? Order != null : player.Carried.IsSingle && player.Carried.Product.Category == ProductCategory.Pack;

        public override void Interact(PlayerController player)
        {
            var carried = player.Carried;
            if (carried == null)
            {
                GameManager.Instance.Online.Pack(Order, player);
                return;
            }
            var product = carried.Product;
            carried.Amount--;
            if (carried.Amount <= 0) player.DestroyCarried();
            GameManager.Instance.OpenPack(product);
        }
    }
}
