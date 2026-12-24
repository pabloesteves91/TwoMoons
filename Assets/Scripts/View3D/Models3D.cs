using System.Collections.Generic;
using UnityEngine;

namespace TwoMoons
{
    /// <summary>
    /// Lädt die 3D-Modelle aus Assets/Art/Models/Resources/Models. Jedes Modell heißt wie das Bild, das es ersetzt (z. B. shelf.fbx).
    /// Materialien namens Palette, Glow und Glass werden durch die gemeinsamen Spiel-Materialien ersetzt, eigene bleiben erhalten.
    /// </summary>
    public static class Models3D
    {
        public const string Folder = "Models/";

        public enum Look { Palette, Glow, Glass, Ghost }

        /// <summary>
        /// Die Spielwelt liegt in der XY-Ebene, „oben“ ist -Z. So bleiben Raster, Wege und Kollisionen genau wie in 2D.
        /// </summary>
        public static readonly Vector3 Up = Vector3.back;

        static readonly Dictionary<string, GameObject> prefabs = new Dictionary<string, GameObject>();
        static readonly Dictionary<Look, Material> materials = new Dictionary<Look, Material>();
        static readonly Dictionary<Texture, Material> textured = new Dictionary<Texture, Material>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetCache()
        {
            prefabs.Clear();
            materials.Clear();
            textured.Clear();
        }

        public static GameObject Prefab(string key)
        {
            if (string.IsNullOrEmpty(key)) return null;
            if (!prefabs.TryGetValue(key, out var prefab))
                prefabs[key] = prefab = Resources.Load<GameObject>(Folder + key);
            return prefab;
        }

        public static bool Has(string key) => Prefab(key) != null;

        /// <summary>Drehung eines Modells, das in Richtung <paramref name="facing"/> (auf dem Raster) schaut.</summary>
        public static Quaternion Facing(Vector2 facing) => Quaternion.LookRotation(new Vector3(facing.x, facing.y, 0f), Up);

        public static GameObject Create(string key, Transform parent, bool ghost = false)
        {
            var model = Object.Instantiate(Prefab(key), parent, false);
            foreach (var renderer in model.GetComponentsInChildren<Renderer>(true))
            {
                var shared = renderer.sharedMaterials;
                for (int i = 0; i < shared.Length; i++)
                {
                    string name = shared[i] != null ? shared[i].name : "Palette";
                    if (ghost) shared[i] = Material(Look.Ghost);
                    else if (name.StartsWith("Palette")) shared[i] = Material(Look.Palette);
                    else if (name.StartsWith("Glow")) shared[i] = Material(Look.Glow);
                    else if (name.StartsWith("Glass")) shared[i] = Material(Look.Glass);
                }
                renderer.sharedMaterials = shared;
                if (ghost) renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            return model;
        }

        public static string MaterialName(Look look) => "Mat" + look;

        /// <summary>Material aus den Resources („Aktualisieren“ legt es an), sonst zur Laufzeit erzeugt.</summary>
        public static Material Material(Look look)
        {
            if (materials.TryGetValue(look, out var material) && material != null) return material;
            material = Resources.Load<Material>(Folder + MaterialName(look));
            if (material == null) material = CreateMaterial(look, Resources.Load<Texture2D>(Folder + "palette"));
            return materials[look] = material;
        }

        public static Material CreateMaterial(Look look, Texture palette)
        {
            bool lit = look == Look.Palette;
            var material = new Material(Shader.Find(lit ? "Universal Render Pipeline/Lit" : "Universal Render Pipeline/Unlit"))
            {
                name = MaterialName(look),
                enableInstancing = true,
            };
            material.SetTexture("_BaseMap", palette);
            if (lit)
            {
                material.SetFloat("_Smoothness", 0.18f);
                material.SetFloat("_Metallic", 0f);
            }
            if (look == Look.Glass || look == Look.Ghost)
            {
                material.SetFloat("_Surface", 1f);
                material.SetFloat("_Blend", 0f);
                material.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.SrcAlpha);
                material.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
                material.SetFloat("_ZWrite", look == Look.Ghost ? 1f : 0f);
                material.SetOverrideTag("RenderType", "Transparent");
                material.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
                material.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent;
                material.SetColor("_BaseColor", new Color(1f, 1f, 1f, look == Look.Glass ? 0.16f : 0.7f));
            }
            return material;
        }

        /// <summary>Beleuchtetes Material mit eigenem Bild (Boden, Karten in der Vitrine).</summary>
        public static Material Textured(Texture texture)
        {
            if (textured.TryGetValue(texture, out var material) && material != null) return material;
            material = new Material(Material(Look.Palette)) { name = texture.name };
            material.SetTexture("_BaseMap", texture);
            return textured[texture] = material;
        }

        /// <summary>Boden aus einem Stück: ein Viereck pro Feld mit dem Bild <paramref name="spriteKey"/>.</summary>
        public static GameObject CreateFloor(string name, string spriteKey, List<Vector2Int> cells, Transform parent)
        {
            var sprite = Art.Get(spriteKey);
            var size = new Vector2(sprite.texture.width, sprite.texture.height);
            var uvMin = sprite.rect.min / size;
            var uvMax = sprite.rect.max / size;
            const float z = 0.02f; // knapp unter Flecken und Teppichen
            var vertices = new List<Vector3>();
            var uvs = new List<Vector2>();
            var normals = new List<Vector3>();
            var triangles = new List<int>();
            foreach (var cell in cells)
            {
                int start = vertices.Count;
                vertices.Add(new Vector3(cell.x, cell.y, z));
                vertices.Add(new Vector3(cell.x, cell.y + 1, z));
                vertices.Add(new Vector3(cell.x + 1, cell.y + 1, z));
                vertices.Add(new Vector3(cell.x + 1, cell.y, z));
                uvs.Add(uvMin);
                uvs.Add(new Vector2(uvMin.x, uvMax.y));
                uvs.Add(uvMax);
                uvs.Add(new Vector2(uvMax.x, uvMin.y));
                for (int i = 0; i < 4; i++) normals.Add(Up);
                triangles.AddRange(new[] { start, start + 1, start + 2, start, start + 2, start + 3 });
            }
            return CreateMeshObject(name, vertices, uvs, normals, triangles, Textured(sprite.texture), parent);
        }

        /// <summary>Vorderseite einer Karte mit ihrem Bild, passend auf das Modell cardIcon.</summary>
        public static void CreateCardFace(CardDef card, Transform parent) =>
            CreateFace(CardArt.Get(card), 0.08f, 0.016f, 0.244f, 0.0135f, 0f, 1f, parent);

        /// <summary>Modell der Hülle: Die BSA 10 Black Label ist schwarz mit Goldrand.</summary>
        public static string SlabKey(int grade) => grade >= Grading.BlackLabel ? "slabBlack" : "slabIcon";

        /// <summary>Karte und Notenschild in der Hülle, vorne und hinten; hinten steht keine Note.</summary>
        public static void CreateSlabFaces(CardDef card, int grade, Transform parent)
        {
            CreateFace(CardArt.Get(card), 0.0765f, 0.024f, 0.228f, 0.0085f, 0f, 1f, parent);
            CreateFace(CardArt.Back, 0.0765f, 0.024f, 0.228f, -0.0085f, 0f, 1f, parent);
            // slabLabels: 12 Reihen, von unten: ohne Note, 1 bis 10, Black Label.
            var labels = Resources.Load<Texture2D>(Folder + "slabLabels");
            if (labels == null) return;
            CreateFace(labels, 0.084f, 0.2495f, 0.2985f, 0.0085f, grade / 12f, (grade + 1) / 12f, parent);
            CreateFace(labels, 0.084f, 0.2495f, 0.2985f, -0.0085f, 0f, 1f / 12f, parent);
        }

        /// <summary>Stehendes Bild in Modell-Koordinaten; bei negativem <paramref name="z"/> schaut es nach hinten.</summary>
        static void CreateFace(Texture texture, float half, float bottom, float top, float z, float vMin, float vMax, Transform parent)
        {
            // +Z ist vorne, von vorne gesehen zeigt -X nach rechts.
            float left = z > 0f ? half : -half;
            var normal = z > 0f ? Vector3.forward : Vector3.back;
            CreateMeshObject("Bild",
                new List<Vector3> { new Vector3(left, bottom, z), new Vector3(left, top, z), new Vector3(-left, top, z), new Vector3(-left, bottom, z) },
                new List<Vector2> { new Vector2(0f, vMin), new Vector2(0f, vMax), new Vector2(1f, vMax), new Vector2(1f, vMin) },
                new List<Vector3> { normal, normal, normal, normal }, new List<int> { 0, 1, 2, 0, 2, 3 }, Textured(texture), parent);
        }

        static GameObject CreateMeshObject(string name, List<Vector3> vertices, List<Vector2> uvs, List<Vector3> normals, List<int> triangles,
            Material material, Transform parent)
        {
            var mesh = new Mesh { name = name };
            mesh.SetVertices(vertices);
            mesh.SetUVs(0, uvs);
            mesh.SetNormals(normals);
            mesh.SetTriangles(triangles, 0);
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial = material;
            return go;
        }

        /// <summary>Warme Sonne von schräg vorne plus weiches Umgebungslicht; DayLight passt beides der Uhrzeit an.</summary>
        public static void SetUpLight(Transform parent)
        {
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(0.62f, 0.6f, 0.7f);
            var go = new GameObject("Sonne");
            go.transform.SetParent(parent, false);
            go.transform.rotation = Quaternion.LookRotation(new Vector3(0.45f, 0.5f, 1f), Vector3.up);
            var light = go.AddComponent<Light>();
            light.type = LightType.Directional;
            light.color = new Color(1f, 0.93f, 0.82f);
            light.intensity = 1.15f;
            light.shadows = LightShadows.Soft;
            light.shadowStrength = 0.6f;
            go.AddComponent<DayLight>();
        }
    }
}
