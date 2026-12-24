using UnityEngine;

namespace TwoMoons
{
    /// <summary>Bühne für das Grading-Ergebnis: Erst sieht man die Rückseite der Hülle, beim Enthüllen dreht sie sich zur Note.</summary>
    public class SlabStage : Stage3D
    {
        /// <summary>Dauer der Drehung in Sekunden.</summary>
        public const float SpinSeconds = 1.1f;
        /// <summary>Höhe des Bühnenbilds im Vergleich zur Hülle; der Rand ist Platz zum Drehen und Aufploppen.</summary>
        public const float PictureHeight = 1.4f;
        const float SlabHeight = 0.314f, Scale = 4f;

        Transform turntable;
        GameObject closed, open;

        public static SlabStage Create(Slab slab)
        {
            var go = new GameObject("Slab-Bühne");
            go.transform.position = new Vector3(320f, 0f, 0f);
            var stage = go.AddComponent<SlabStage>();
            stage.SetUpCamera(SlabHeight * Scale * PictureHeight);
            stage.turntable = new GameObject("Drehteller").transform;
            stage.turntable.SetParent(go.transform, false);
            // Eine schwarze Hülle würde das Black Label schon vorher verraten: Getauscht wird, wenn man nur die Kante sieht.
            stage.closed = stage.AddSlab(slab, "slabIcon");
            stage.open = stage.AddSlab(slab, Models3D.SlabKey(slab.grade));
            stage.Pose(-1f);
            return stage;
        }

        GameObject AddSlab(Slab slab, string key)
        {
            var holder = new GameObject(key).transform;
            holder.SetParent(turntable, false);
            holder.localScale = Vector3.one * Scale;
            holder.localPosition = Vector3.down * (SlabHeight * Scale / 2f);
            Models3D.CreateSlabFaces(slab.Card, slab.grade, Models3D.Create(key, holder).transform);
            return holder.gameObject;
        }

        /// <summary><paramref name="time"/>: Sekunden seit dem Enthüllen, negativ = noch verdeckt.</summary>
        public void Pose(float time)
        {
            float spin = Mathf.Clamp01(time / SpinSeconds);
            // Schnell los, sanft auslaufen: eineinhalb Drehungen von der Rückseite zur Vorderseite.
            float angle = 540f * (1f - Mathf.Pow(1f - spin, 3f));
            float sway = Mathf.Sin(Time.unscaledTime * 1.3f) * 20f * Mathf.Max(1f - spin * 4f, Mathf.Clamp01((time - SpinSeconds) * 0.7f));
            closed.SetActive(angle < 90f);
            open.SetActive(angle >= 90f);
            turntable.localEulerAngles = new Vector3(4f, angle + sway, 0f);
        }

        public void SetSize(float size) => turntable.localScale = Vector3.one * size;
    }
}
