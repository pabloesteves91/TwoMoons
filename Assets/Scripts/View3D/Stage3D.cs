using UnityEngine;

namespace TwoMoons
{
    /// <summary>Kleine Bühne weit weg vom Laden. Ihre eigene Kamera filmt sie in ein Bild, das ein Menü anzeigt.</summary>
    public abstract class Stage3D : MonoBehaviour
    {
        const float FieldOfView = 20f;

        Camera cam;
        RenderTexture picture;

        /// <summary>Kamera, die von vorne (-Z) auf die Mitte schaut und dort <paramref name="height"/> Einheiten hoch sieht.</summary>
        protected void SetUpCamera(float height)
        {
            var lens = new GameObject("Kamera");
            lens.transform.SetParent(transform, false);
            float distance = height / 2f / Mathf.Tan(FieldOfView / 2f * Mathf.Deg2Rad);
            lens.transform.localPosition = new Vector3(0f, 0f, -distance);
            cam = lens.AddComponent<Camera>();
            cam.fieldOfView = FieldOfView;
            cam.nearClipPlane = 1f;
            cam.farClipPlane = 20f;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = Color.clear;
            cam.allowHDR = false; // sonst geht die Durchsichtigkeit verloren
            cam.depth = -10f;
        }

        /// <summary>Zeigt das Bild der Bühne an dieser Stelle im Menü.</summary>
        public void Draw(Rect area)
        {
            // Doppelt so groß filmen und verkleinert zeigen glättet die Kanten.
            float scale = Mathf.Min(2f, 2160f / Screen.height) * Screen.height / UiKit.VirtualHeight;
            int w = Mathf.Max(1, Mathf.RoundToInt(area.width * scale)), h = Mathf.Max(1, Mathf.RoundToInt(area.height * scale));
            if (picture == null || picture.width != w || picture.height != h)
            {
                ReleasePicture();
                picture = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32) { filterMode = FilterMode.Bilinear };
                cam.targetTexture = picture;
                return; // im nächsten Bild ist es gefilmt
            }
            GUI.DrawTexture(area, picture, ScaleMode.StretchToFill, true);
        }

        void ReleasePicture()
        {
            if (picture == null) return;
            cam.targetTexture = null;
            picture.Release();
            Destroy(picture);
        }

        protected virtual void OnDestroy() => ReleasePicture();
    }
}
