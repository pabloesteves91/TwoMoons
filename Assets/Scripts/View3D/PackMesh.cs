using UnityEngine;

namespace TwoMoons
{
    /// <summary>
    /// Rechnet die Folie eines Booster-Packs aus: unten die Tüte, oben der Streifen, der beim Aufreißen
    /// von links nach rechts abgeht und sich dabei aufrollt. Der Betrachter schaut in Richtung +Z.
    /// </summary>
    public static class PackMesh
    {
        public const float Width = 0.96f;
        public const float Height = 1.5f;
        /// <summary>Hier reißt die Folie. Die Karten (Höhe 1,12) enden knapp darunter.</summary>
        public const float TearY = 0.55f;
        const float Half = Width / 2f;
        const float Crimp = 0.09f;
        const float Curl = 0.3f;
        const int Columns = 64;
        const int BodyRows = 44;
        const int StripRows = 10;

        public class Part
        {
            public Vector3[] Vertices;
            public Vector2[] Uvs;
            /// <summary>Außen bedruckt, innen silbern.</summary>
            public int[] Outside, Inside;
            public bool Strip;
        }

        public static Part Create(bool strip)
        {
            int rows = strip ? StripRows : BodyRows;
            int sheet = (Columns + 1) * (rows + 1);
            var part = new Part
            {
                Strip = strip,
                // Vier Lagen: vorne außen, hinten außen, vorne innen, hinten innen – getrennt, damit jede ihr eigenes Licht bekommt.
                Vertices = new Vector3[sheet * 4],
                Uvs = new Vector2[sheet * 4],
                Outside = new int[Columns * rows * 12],
                Inside = new int[Columns * rows * 12],
            };
            for (int layer = 0; layer < 4; layer++)
            {
                var triangles = layer < 2 ? part.Outside : part.Inside;
                int t = layer % 2 * Columns * rows * 6;
                bool towardsViewer = layer == 0 || layer == 3;
                for (int r = 0; r < rows; r++)
                for (int c = 0; c < Columns; c++)
                {
                    int a = layer * sheet + r * (Columns + 1) + c, b = a + Columns + 1;
                    triangles[t++] = a;
                    triangles[t++] = towardsViewer ? b : b + 1;
                    triangles[t++] = towardsViewer ? b + 1 : b;
                    triangles[t++] = a;
                    triangles[t++] = towardsViewer ? b + 1 : a + 1;
                    triangles[t++] = towardsViewer ? a + 1 : b + 1;
                }
            }
            Update(part, 0f);
            return part;
        }

        /// <summary>Folie beim Riss-Fortschritt <paramref name="tear"/> (0 = zu, 1 = ganz ab).</summary>
        public static void Update(Part part, float tear)
        {
            int rows = part.Strip ? StripRows : BodyRows;
            float front = Mathf.Lerp(-Half, Half, tear);
            int i = 0;
            for (int layer = 0; layer < 4; layer++)
            for (int r = 0; r <= rows; r++)
            for (int c = 0; c <= Columns; c++, i++)
            {
                float u = c * 2f / Columns - 1f;
                float edge = TearY + Jag(c);
                // Schweißnähte oben und unten sind gezackt.
                float zigzag = c % 2 == 0 ? 0f : 0.014f;
                float y = part.Strip
                    ? Mathf.Lerp(edge, Height / 2f - zigzag, r / (float)rows)
                    : Mathf.Lerp(zigzag - Height / 2f, edge, r / (float)rows);
                part.Uvs[i] = new Vector2((u + 1f) / 2f, y / Height + 0.5f);
                float side = layer % 2 == 0 ? -1f : 1f;
                float x = u * Half * (1f - 0.04f * Pillow(y));
                float torn = Mathf.Clamp01((front - x) / 0.25f);
                float z = side * Thickness(u, y, side, part.Strip ? 0f : torn);

                float loose = front - x;
                if (part.Strip && loose > 0f)
                {
                    // Abgerissener Teil rollt sich zum Betrachter hin auf und hebt sich an.
                    float angle = loose / Curl;
                    float radius = Curl + z;
                    x = front - Mathf.Sin(angle) * radius;
                    z = Mathf.Cos(angle) * radius - Curl;
                    y += loose * loose * 0.22f;
                }
                part.Vertices[i] = new Vector3(x, y, z);
            }
        }

        /// <summary>Unregelmäßige Risskante, für Tüte und Streifen gleich.</summary>
        static float Jag(int column) => 0.008f * Mathf.Sin(column * 1.9f) + 0.006f * Mathf.Sin(column * 0.63f + 1f);

        /// <summary>0 an den Schweißnähten, 1 in der prallen Mitte.</summary>
        static float Pillow(float y) => Mathf.Sin(Mathf.Clamp01((Height / 2f - Crimp - Mathf.Abs(y)) / 0.3f) * Mathf.PI / 2f);

        static float Thickness(float u, float y, float side, float torn)
        {
            float across = Mathf.Sqrt(Mathf.Max(0f, 1f - u * u * Mathf.Abs(u)));
            float pillow = Pillow(y);
            float creases = 0.011f * pillow * (1f - pillow) * 4f * Mathf.Sin(u * 21f + side);
            float ripple = 0.004f * pillow * Mathf.Sin(u * 7f + y * 11f + side * 2f);
            // Aufgerissen steht der Rand etwas offen.
            float mouth = 0.06f * torn * Mathf.Clamp01(1f - (TearY - y) / 0.45f);
            return across * (0.004f + 0.1f * pillow + creases + ripple + mouth);
        }
    }
}
