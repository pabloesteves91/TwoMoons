using UnityEngine;

namespace TwoMoons
{
    /// <summary>Regentag: Tropfen über der Straße, nasser Asphalt und Regenrauschen. Hängt am Straßen-Boden.</summary>
    public class RainView : MonoBehaviour
    {
        // Niedrig und nur vor dem Laden, damit die Tropfen nicht im Laden zu sehen sind (er hat kein Dach).
        const float Height = 2.4f, FallSpeed = 7f;

        public static bool Raining
        {
            get
            {
                var game = GameManager.Instance;
                return game != null && game.TodayEvent == DayEvent.Rain && game.Phase != GamePhase.MainMenu;
            }
        }

        ParticleSystem drops;
        Material street, water;
        Color dryColor;
        float drySmoothness;
        bool wet;

        void Start()
        {
            street = GetComponent<MeshRenderer>().material;
            dryColor = street.GetColor("_BaseColor");
            drySmoothness = street.GetFloat("_Smoothness");

            var go = new GameObject("Regen");
            go.transform.SetParent(transform, false);
            go.transform.position = new Vector3(ShopGrid.Width / 2f, -0.35f, -Height);
            drops = go.AddComponent<ParticleSystem>();
            drops.Stop();
            // „Unten“ ist +Z, genau dorthin schickt die Kasten-Form die Tropfen.
            var main = drops.main;
            main.startSpeed = FallSpeed;
            main.startLifetime = Height / FallSpeed;
            main.startSize = 0.022f;
            main.maxParticles = 600;
            main.playOnAwake = false;
            var shape = drops.shape;
            shape.shapeType = ParticleSystemShapeType.Box;
            shape.scale = new Vector3(ShopGrid.Width + 4f, 1.9f, 0.3f);
            var emission = drops.emission;
            emission.rateOverTime = 38f * ShopGrid.Width;
            var look = go.GetComponent<ParticleSystemRenderer>();
            look.renderMode = ParticleSystemRenderMode.Stretch;
            look.velocityScale = 0.035f;
            look.lengthScale = 1f;
            water = new Material(Models3D.Material(Models3D.Look.Glass));
            water.SetTexture("_BaseMap", Texture2D.whiteTexture);
            water.SetColor("_BaseColor", new Color(0.8f, 0.9f, 1f, 0.5f));
            look.sharedMaterial = water;
        }

        void Update()
        {
            SoundManager.SetRain(Raining && GameManager.Instance.Phase != GamePhase.Summary);
            if (Raining == wet) return;
            wet = Raining;
            if (wet) drops.Play();
            else drops.Stop();
            street.SetColor("_BaseColor", wet ? dryColor * new Color(0.62f, 0.66f, 0.78f, 1f) : dryColor);
            street.SetFloat("_Smoothness", wet ? 0.85f : drySmoothness);
        }

        void OnDestroy()
        {
            SoundManager.SetRain(false);
            Destroy(street);
            Destroy(water);
        }
    }
}
