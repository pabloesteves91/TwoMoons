using System.Collections.Generic;
using UnityEngine;

namespace TwoMoons
{
    /// <summary>
    /// Spielt die Bewegungen einer Figur ab: Stehen, Gehen, Rennen, Sitzen, Tragen, Jubeln.
    /// Die Schritte passen zur zurückgelegten Strecke (kein Rutschen), alle Übergänge sind weich.
    /// </summary>
    public class FigureMotion
    {
        /// <summary>Die Figuren sind lebensgroß gebaut; im Spiel passen sie so zu den Möbeln.</summary>
        public const float Scale = 0.8f;
        /// <summary>Kopfhöhe im Spiel.</summary>
        public const float Height = 1.42f;
        /// <summary>Weg in Feldern pro Schleife der Bewegung (gemessen an den Füßen).</summary>
        const float WalkStride = 1.95f * Scale;
        const float RunStride = 2.24f * Scale;
        const float RunFrom = 3f;
        const float Blend = 0.18f;
        /// <summary>Armhaltung mit Karton bzw. mit einem einzelnen Stück.</summary>
        public const string Carry = "Carry", Hold = "Hold";

        static readonly Dictionary<string, AnimationClip[]> library = new Dictionary<string, AnimationClip[]>();

        readonly Animation animation;
        string current;
        string armPose;
        readonly Transform handL, handR;

        /// <summary>Punkt zwischen den Händen (Welt).</summary>
        public Vector3 Hands => (handL.position + handR.position) * 0.5f;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetCache() => library.Clear();

        public FigureMotion(GameObject model)
        {
            handL = handR = model.transform;
            foreach (var bone in model.GetComponentsInChildren<Transform>())
            {
                if (!bone.name.StartsWith("Middle1")) continue;
                if (bone.name.EndsWith("L")) handL = bone;
                else handR = bone;
            }
            // Das Mesh heißt „Men“ oder „Women“ – so heißt auch die passende Bewegungsdatei.
            var skin = model.GetComponentInChildren<SkinnedMeshRenderer>();
            if (skin == null) return;
            var clips = Clips(skin.name);
            if (clips.Length == 0) return;

            animation = model.GetComponent<Animation>();
            if (animation == null) animation = model.AddComponent<Animation>();
            animation.playAutomatically = false;
            animation.cullingType = AnimationCullingType.AlwaysAnimate;
            foreach (var clip in clips)
            {
                // Blender stellt den Skelettnamen voran: „Men|Walk“.
                string name = clip.name.Substring(clip.name.LastIndexOf('|') + 1);
                animation.AddClip(clip, name);
                animation[name].wrapMode = WrapMode.Loop;
            }

            // Tragen betrifft nur die Arme, die Beine gehen weiter.
            foreach (string pose in new[] { Carry, Hold })
            {
                var state = animation[pose];
                if (state == null) continue;
                state.layer = 1;
                foreach (var bone in model.GetComponentsInChildren<Transform>())
                    if (bone.name.StartsWith("UpperArm")) state.AddMixingTransform(bone, true);
            }
            Play("Idle", 0f);
            // Nicht alle Figuren atmen im Gleichtakt.
            if (animation["Idle"] != null) animation["Idle"].normalizedTime = Random.value;
        }

        static AnimationClip[] Clips(string group)
        {
            if (!library.TryGetValue(group, out var clips))
                library[group] = clips = Resources.LoadAll<AnimationClip>(Models3D.Folder + "motions" + group);
            return clips;
        }

        /// <summary>Jedes Frame: passende Bewegung zum Zustand der Figur.</summary>
        /// <param name="arms"><see cref="Carry"/>, <see cref="Hold"/> oder null (Hände frei)</param>
        public void Animate(float speed, string arms, bool sitting, bool cheering)
        {
            if (animation == null) return;
            // Nach dem Aus- und Einblenden steht die Animation still.
            if (!animation.isPlaying) current = armPose = null;

            if (sitting) Play("Sit", Blend * 1.5f);
            else if (cheering) Play("Cheer", Blend);
            else if (speed > RunFrom) Play("Run", Blend, speed / RunStride);
            else if (speed > 0.25f) Play("Walk", Blend, speed / WalkStride);
            else Play("Idle", Blend);

            if (arms == armPose) return;
            if (arms != null && animation[arms] != null) animation.CrossFade(arms, Blend);
            else if (armPose != null && animation[armPose] != null) animation.Blend(armPose, 0f, Blend);
            armPose = arms;
        }

        /// <param name="loopsPerSecond">0 = im Originaltempo</param>
        void Play(string name, float fade, float loopsPerSecond = 0f)
        {
            var state = animation[name];
            if (state == null) return;
            if (loopsPerSecond > 0f) state.normalizedSpeed = loopsPerSecond;
            if (current == name) return;
            current = name;
            animation.CrossFade(name, fade);
        }
    }
}
