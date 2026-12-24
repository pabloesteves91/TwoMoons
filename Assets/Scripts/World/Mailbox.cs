namespace TwoMoons
{
    /// <summary>Briefkasten draußen rechts vom Eingang: eingepackte Online-Bestellungen hier einwerfen.</summary>
    public class Mailbox : Interactable
    {
        public override string GetPrompt(PlayerController player) =>
            CanInteract(player) ? "Päckchen verschicken" : "Briefkasten – für Päckchen aus dem Online-Shop";

        public override bool CanInteract(PlayerController player) => player.Carried != null && player.Carried.Product == Catalog.Parcel;

        public override void Interact(PlayerController player)
        {
            player.DestroyCarried();
            GameManager.Instance.Online.Ship();
        }
    }
}
