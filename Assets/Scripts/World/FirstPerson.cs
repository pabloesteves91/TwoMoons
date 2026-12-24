using UnityEngine;

namespace TwoMoons
{
    /// <summary>Die Plätze, an denen man durch die Augen der Figur schaut. CameraFit fährt hin und wieder zurück.</summary>
    public static class FirstPerson
    {
        public enum View { None, Computer, Register, PackTable, Showcase, Duel }

        /// <summary>Um so viel rückt die Kamera an der Vitrine nach rechts, damit das Menü daneben passt.</summary>
        const float ShowcaseShift = 0.8f;

        public static View Wanted(GameManager game)
        {
            if (game == null || game.BuildMode || game.Phase == GamePhase.Summary) return View.None;
            if (game.ComputerOpen) return View.Computer;
            if (game.Duel != null) return View.Duel;
            if (game.OpenShowcase != null) return View.Showcase;
            if (game.OpenedPack != null) return View.PackTable;
            if (game.RegisterView || game.WishOffer != null || game.SellerOffer != null) return View.Register;
            return View.None;
        }

        /// <summary>Kameraplatz für eine Ansicht. Wird nur gefragt, solange sie wirklich offen ist.</summary>
        public static void Eye(View view, GameManager game, float aspect, out Vector3 position, out Quaternion rotation, out float fieldOfView)
        {
            fieldOfView = 50f;
            switch (view)
            {
                case View.Computer:
                    fieldOfView = Computer.FieldOfView;
                    Computer.Eye(aspect, out position, out rotation);
                    return;
                case View.Register:
                    fieldOfView = 55f;
                    // Bei Ankauf und Wunsch blickt man etwas nach rechts: links steht der Kunde, daneben ist Platz fürs Fenster.
                    float turn = !game.RegisterView && aspect > 1.6f ? -1.3f : 0.1f;
                    Look(ShopGrid.CellToWorld(ShopGrid.RegisterCell), new Vector3(-0.35f, 0.95f, 1.62f), new Vector3(turn, -1.9f, 0.95f), out position, out rotation);
                    return;
                case View.PackTable:
                    fieldOfView = 45f;
                    Look(ShopGrid.CellToWorld(ShopGrid.PackTableCell), new Vector3(0f, -0.95f, 1.55f), new Vector3(0f, -0.05f, 0.75f), out position, out rotation);
                    return;
                case View.Showcase:
                    // Auf schmalen Fenstern liegt das Menü mittig darüber.
                    float shift = aspect > 1.6f ? ShowcaseShift : 0f;
                    Look(ShopGrid.CellToWorld(game.OpenShowcase.Cell), new Vector3(shift, -1.5f, 1.6f), new Vector3(shift, 0f, 0.75f), out position, out rotation);
                    return;
                default:
                    // Vom freien Platz über den Spieltisch zum Gegner.
                    var table = ShopGrid.CellToWorld(game.Duel.Table);
                    float side = Mathf.Sign(game.Duel.Guest.transform.position.x - table.x);
                    Look(table, new Vector3(-0.95f * side, 0f, 1.5f), new Vector3(side, 0f, 0.95f), out position, out rotation);
                    return;
            }
        }

        /// <summary>Beide Punkte vom Feld aus gemessen: x = rechts, y = nach hinten, z = Höhe.</summary>
        static void Look(Vector3 cell, Vector3 eye, Vector3 target, out Vector3 position, out Quaternion rotation)
        {
            position = View3D.Above(cell + new Vector3(eye.x, eye.y, 0f), eye.z);
            rotation = Quaternion.LookRotation(View3D.Above(cell + new Vector3(target.x, target.y, 0f), target.z) - position, Models3D.Up);
        }
    }
}
