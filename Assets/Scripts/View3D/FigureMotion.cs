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

        static readonly Dictionary<string, AnimationClip[]> library = new Dictionary<string, AnimationClip[]>();

        readonly Animation animation;
        string current;
        bool carrying;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetCache() => library.Clear();

        public FigureMotion(GameObject model)
        {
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
            var carry = animation["Carry"];
            if (carry != null)
            {
                carry.layer = 1;
                foreach (var bone in model.GetComponentsInChildren<Transform>())
                    if (bone.name.StartsWith("UpperArm")) carry.AddMixingTransform(bone, true);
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
        public void Animate(float speed, bool carry, bool sitting, bool cheering)
        {
            if (animation == null) return;
            // Nach dem Aus- und Einblenden steht die Animation still.
            if (!animation.isPlaying) current = null;

            if (sitting) Play("Sit", Blend * 1.5f);
            else if (cheering) Play("Cheer", Blend);
            else if (speed > RunFrom) Play("Run", Blend, speed / RunStride);
            else if (speed > 0.25f) Play("Walk", Blend, speed / WalkStride);
            else Play("Idle", Blend);

            if (carry == carrying && current != null) return;
            carrying = carry;
            if (carry) animation.CrossFade("Carry", Blend);
            else animation.Blend("Carry", 0f, Blend);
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
