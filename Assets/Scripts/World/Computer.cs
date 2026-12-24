using UnityEngine;

namespace TwoMoons
{
    /// <summary>
    /// Computer hinter der Theke: Hier wird Ware bestellt. Beim Öffnen fährt die Kamera vor den Bildschirm (CameraFit),
    /// genau darauf zeichnet ComputerUI den Browser.
    /// </summary>
    public class Computer : Interactable
    {
        // Ecken der Bildschirmfläche im Modell (Vorlagen/blender/models.py, computer), vom Boden in der Feldmitte aus gemessen.
        static readonly Vector3 LowerLeft = new Vector3(-0.398f, 0.161f, -0.747f);
        static readonly Vector3 UpperRight = new Vector3(0.246f, 0.216f, -1.152f);

        /// <summary>Blickwinkel vor dem Bildschirm; so weit offen, dass die Kamera noch über dem Schreibtisch steht.</summary>
        public const float FieldOfView = 45f;
        /// <summary>Anteil der Bildhöhe bzw. -breite, den der Bildschirm höchstens füllt.</summary>
        const float FillHeight = 0.85f, FillWidth = 0.94f;
        /// <summary>Bildschirm etwas über der Mitte, damit unten noch der Schreibtisch zu sehen ist.</summary>
        const float Lift = 0.035f;

        static Vector3 Origin => ShopGrid.CellToWorld(ShopGrid.ComputerCell);

        public override string GetPrompt(PlayerController player) => "Computer: Ware bestellen";

        public override void Interact(PlayerController player) => GameManager.Instance.ComputerOpen = true;

        /// <summary>Kameraplatz genau senkrecht vor dem Bildschirm, dann ist er im Bild ein gerades Rechteck.</summary>
        public static void Eye(float aspect, out Vector3 position, out Quaternion rotation)
        {
            var up = new Vector3(0f, UpperRight.y - LowerLeft.y, UpperRight.z - LowerLeft.z);
            float height = up.magnitude, width = UpperRight.x - LowerLeft.x;
            up /= height;
            var forward = Vector3.Cross(Vector3.right, up);
            float view = Mathf.Max(height / FillHeight, width / FillWidth / aspect);
            float distance = view * 0.5f / Mathf.Tan(FieldOfView * 0.5f * Mathf.Deg2Rad);
            position = Origin + (LowerLeft + UpperRight) * 0.5f - forward * distance - up * (view * Lift);
            rotation = Quaternion.LookRotation(forward, up);
        }

        /// <summary>Wo der Bildschirm gerade zu sehen ist, in Menü-Pixeln.</summary>
        public static Rect ScreenRect(Camera camera)
        {
            float scale = Screen.height / UiKit.VirtualHeight;
            var a = camera.WorldToScreenPoint(Origin + LowerLeft);
            var b = camera.WorldToScreenPoint(Origin + UpperRight);
            return Rect.MinMaxRect(a.x / scale, (Screen.height - b.y) / scale, b.x / scale, (Screen.height - a.y) / scale);
        }
    }
}
