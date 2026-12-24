namespace TwoMoons
{
    /// <summary>Ein Kunde wartet am Spieltisch auf einen Gegner: [E] = Kartenduell.</summary>
    public class DuelInvite : Interactable
    {
        Customer guest;

        public void Init(Customer customer) => guest = customer;

        public override string GetPrompt(PlayerController player)
        {
            if (guest == null || !guest.WantsDuel) return null;
            if (player.Carried != null) return "Für ein Duell brauchst du freie Hände";
            return Duel.CanPlay(GameManager.Instance.Collection)
                ? "Kartenduell spielen"
                : $"Für ein Duell brauchst du {Duel.Rounds} verschiedene Karten";
        }

        public override bool CanInteract(PlayerController player) =>
            guest != null && guest.WantsDuel && player.Carried == null && Duel.CanPlay(GameManager.Instance.Collection);

        public override void Interact(PlayerController player) => GameManager.Instance.StartDuel(guest);
    }
}
