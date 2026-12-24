using UnityEngine;

namespace TwoMoons
{
    /// <summary>
    /// Kamera wie bei den Sims: schräg von oben, der ganze Laden passt bei jeder Fenstergröße ins Bild.
    /// Mausrad = heranzoomen (folgt dann der Spielfigur), rechte Maustaste ziehen = drehen.
    /// An manchen Plätzen (siehe FirstPerson) fährt sie in die Ich-Perspektive und danach wieder zurück.
    /// </summary>
    [RequireComponent(typeof(Camera))]
    public class CameraFit : MonoBehaviour
    {
        const float FieldOfView = 28f;
        const float Tilt = 49f;
        const float MaxYaw = 32f;
        const float MinZoom = 0.4f;
        /// <summary>Freier Rand für Kopfzeile und Hinweise (Anteil der Bildhöhe).</summary>
        const float TopMargin = 0.08f;
        const float BottomMargin = 0.06f;
        const float SideMargin = 0.015f;
        /// <summary>Dauer der Fahrt in die Ich-Perspektive in Sekunden.</summary>
        const float TravelSeconds = 0.7f;
        const float NearShop = 1f, NearEyes = 0.1f;
        public static readonly Color ShopBackground = new Color(0.12f, 0.08f, 0.06f);

        /// <summary>Die Kamera steht still vor dem Bildschirm.</summary>
        public static bool AtComputer { get; private set; }
        public static bool InFirstPerson { get; private set; }
        /// <summary>Straßenseite gegenüber, nur in der Ich-Perspektive sichtbar.</summary>
        public static GameObject Houses;

        Camera cam;
        float yaw, targetYaw;
        float zoom = 1f, targetZoom = 1f;
        Vector3 focus;
        /// <summary>Wohin die Kamera gerade fährt oder woher sie zurückkommt; 0 = Laden, 1 = dort.</summary>
        FirstPerson.View view;
        float travel;
        Vector3 eye;
        Quaternion gaze = Quaternion.identity;
        float eyeFieldOfView = FieldOfView;
        PlayerController hiddenPlayer;

        void Awake()
        {
            cam = GetComponent<Camera>();
            cam.orthographic = false;
            cam.fieldOfView = FieldOfView;
            cam.nearClipPlane = NearShop;
            cam.farClipPlane = 120f;
        }

        void LateUpdate()
        {
            var game = GameManager.Instance;
            bool playing = game != null && !game.InputLocked;
            if (playing || (game != null && game.BuildMode))
            {
                targetZoom = Mathf.Clamp(targetZoom - GameInput.Zoom * 0.12f, MinZoom, 1f);
                // Im Bau-Modus bedeutet die rechte Maustaste „Abbrechen“.
                if (!game.BuildMode) targetYaw = Mathf.Clamp(targetYaw - GameInput.CameraDrag * 0.18f, -MaxYaw, MaxYaw);
            }
            if (game != null && game.Phase == GamePhase.MainMenu)
            {
                targetZoom = 1f;
                targetYaw = 0f;
            }
            float smooth = 1f - Mathf.Exp(-10f * Time.unscaledDeltaTime);
            zoom = Mathf.Lerp(zoom, targetZoom, smooth);
            yaw = Mathf.Lerp(yaw, targetYaw, smooth);

            transform.rotation = Quaternion.AngleAxis(yaw, Vector3.back) *
                                 Quaternion.LookRotation(new Vector3(0f, Mathf.Cos(Tilt * Mathf.Deg2Rad), Mathf.Sin(Tilt * Mathf.Deg2Rad)), Models3D.Up);
            FitShop(out var center, out float distance);

            // Herangezoomt der Figur folgen, ganz herausgezoomt den Laden mittig zeigen.
            var player = game != null && game.Player != null ? game.Player.transform.position : center;
            float follow = Mathf.InverseLerp(1f, 0.75f, zoom);
            focus = Vector3.Lerp(focus, player, smooth);
            transform.position = Vector3.Lerp(center, View3D.Above(focus, 0.5f), follow) - transform.forward * (distance * zoom);
            MoveToEyes(game);
        }

        /// <summary>Überblendet von der normalen Kamera in die Ich-Perspektive.</summary>
        void MoveToEyes(GameManager game)
        {
            var wanted = FirstPerson.Wanted(game);
            if (travel <= 0f) view = wanted;
            // Zu einem anderen Platz geht es erst zurück in den Laden.
            bool there = wanted != FirstPerson.View.None && wanted == view;
            travel = Mathf.MoveTowards(travel, there ? 1f : 0f, Time.unscaledDeltaTime / TravelSeconds);
            AtComputer = travel >= 1f && view == FirstPerson.View.Computer;
            InFirstPerson = travel > 0.35f;
            if (Houses != null && Houses.activeSelf != InFirstPerson) Houses.SetActive(InFirstPerson);

            // Sonst flöge die Kamera durch den Kopf der Figur.
            var player = InFirstPerson && game != null ? game.Player : null;
            if (player != hiddenPlayer)
            {
                ShowPlayer(hiddenPlayer, true);
                ShowPlayer(player, false);
                hiddenPlayer = player;
            }

            float blend = Mathf.SmoothStep(0f, 1f, travel);
            if (there) FirstPerson.Eye(view, game, cam.aspect, out eye, out gaze, out eyeFieldOfView);
            cam.fieldOfView = Mathf.Lerp(FieldOfView, eyeFieldOfView, blend);
            cam.nearClipPlane = Mathf.Lerp(NearShop, NearEyes, blend);
            cam.backgroundColor = Color.Lerp(ShopBackground, DayLight.Sky, blend);
            if (blend <= 0f) return;
            transform.SetPositionAndRotation(Vector3.Lerp(transform.position, eye, blend), Quaternion.Slerp(transform.rotation, gaze, blend));
        }

        static void ShowPlayer(PlayerController player, bool visible)
        {
            if (player == null) return;
            foreach (var look in player.GetComponentsInChildren<View3D>(true)) look.enabled = visible;
        }

        /// <summary>Kleinster Abstand, bei dem alle Ecken des Ladens zwischen den Rändern liegen (direkt ausgerechnet).</summary>
        void FitShop(out Vector3 center, out float distance)
        {
            float tanY = Mathf.Tan(FieldOfView * 0.5f * Mathf.Deg2Rad), tanX = tanY * cam.aspect;
            float left = -(1f - 2f * SideMargin) * tanX, right = -left;
            float low = -(1f - 2f * BottomMargin) * tanY, high = (1f - 2f * TopMargin) * tanY;
            var inverse = Quaternion.Inverse(transform.rotation);
            // Kamera bei c: für jede Ecke p muss (p.x - c.x) / (p.z - c.z) in [left, right] liegen, ebenso y.
            float maxRight = float.MinValue, minLeft = float.MaxValue, maxHigh = float.MinValue, minLow = float.MaxValue;
            for (int i = 0; i < 8; i++)
            {
                var corner = new Vector3((i & 1) == 0 ? 0f : ShopGrid.Width, (i & 2) == 0 ? 0f : ShopGrid.Height, 0f);
                // Hinten ist die Wand hoch, vorne niedrig.
                if ((i & 4) != 0) corner.z = (i & 2) == 0 ? -0.6f : -2.2f;
                var p = inverse * corner;
                maxRight = Mathf.Max(maxRight, p.x - right * p.z);
                minLeft = Mathf.Min(minLeft, p.x - left * p.z);
                maxHigh = Mathf.Max(maxHigh, p.y - high * p.z);
                minLow = Mathf.Min(minLow, p.y - low * p.z);
            }
            // c.x - right * c.z >= maxRight und c.x - left * c.z <= minLeft  =>  c.z <= (minLeft - maxRight) / (right - left)
            float zx = (minLeft - maxRight) / (right - left);
            float zy = (minLow - maxHigh) / (high - low);
            float z = Mathf.Min(zx, zy);
            float x = (maxRight + right * z + minLeft + left * z) * 0.5f;
            float y = (maxHigh + high * z + minLow + low * z) * 0.5f;
            var position = transform.rotation * new Vector3(x, y, z);
            // Punkt am Boden, auf den die Kamera schaut
            var forward = transform.forward;
            distance = -position.z / forward.z;
            center = position + forward * distance;
        }
    }
}
