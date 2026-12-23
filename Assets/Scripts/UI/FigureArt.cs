using System.Collections.Generic;
using UnityEngine;

namespace TwoMoons
{
    /// <summary>
    /// Bilder der 3D-Figuren für Menü und Zwischenszenen (Assets/Art/Figures, erzeugt mit Vorlagen/blender/portraits.py).
    /// Jedes Bild ist quadratisch, die Füße stehen auf der Unterkante, die Figur schaut nach rechts.
    /// </summary>
    public static class FigureArt
    {
        /// <summary>Bilder pro Gehschleife in name_walk.png.</summary>
        const int WalkFrames = 8;
        /// <summary>Weg einer Gehschleife im Verhältnis zur Bildgröße (1,95 m bei 2 m Bildhöhe).</summary>
        const float WalkStride = 0.97f;

        static readonly Dictionary<string, Texture2D> cache = new Dictionary<string, Texture2D>();

        static Texture2D Get(string name)
        {
            if (!cache.TryGetValue(name, out var texture) || texture == null)
                cache[name] = texture = Resources.Load<Texture2D>("Figures/" + name);
            return texture;
        }

        public static void Draw(string name, Rect rect, bool flip = false) => Draw(Get(name), rect, new Rect(0f, 0f, 1f, 1f), flip);

        /// <summary>Gehende Figur. <paramref name="walked"/> = zurückgelegter Weg in derselben Einheit wie das Rechteck.</summary>
        public static void DrawWalking(string name, Rect rect, float walked, bool flip = false)
        {
            int frame = Mathf.FloorToInt(Mathf.Repeat(walked / (rect.width * WalkStride), 1f) * WalkFrames) % WalkFrames;
            Draw(Get(name + "_walk"), rect, new Rect((float)frame / WalkFrames, 0f, 1f / WalkFrames, 1f), flip);
        }

        /// <summary>Nur der Kopf (quadratischer Ausschnitt).</summary>
        public static void DrawHead(string name, Rect rect) => Draw(Get(name), rect, new Rect(0.41f, 0.77f, 0.19f, 0.19f), false);

        static void Draw(Texture2D texture, Rect rect, Rect uv, bool flip)
        {
            if (texture == null) return;
            if (flip) uv = new Rect(uv.xMax, uv.y, -uv.width, uv.height);
            GUI.DrawTextureWithTexCoords(rect, texture, uv);
        }
    }
}
