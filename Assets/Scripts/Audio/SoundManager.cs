using System.Collections.Generic;
using UnityEngine;

namespace TwoMoons
{
    /// <summary>Spielt Musik und Soundeffekte. Die Lautstärken werden gespeichert.</summary>
    public class SoundManager : MonoBehaviour
    {
        const string MusicVolumeKey = "TwoMoons.MusicVolume";
        const string EffectsVolumeKey = "TwoMoons.EffectsVolume";

        static SoundManager instance;
        static AudioLibrary library;
        static readonly Dictionary<string, AudioClip> cache = new Dictionary<string, AudioClip>();

        AudioSource music;
        AudioSource effects;
        AudioSource rain;
        bool raining;

        public static float MusicVolume
        {
            get => PlayerPrefs.GetFloat(MusicVolumeKey, 0.5f);
            set
            {
                PlayerPrefs.SetFloat(MusicVolumeKey, Mathf.Clamp01(value));
                if (instance != null) instance.music.volume = MusicVolume;
            }
        }

        public static float EffectsVolume
        {
            get => PlayerPrefs.GetFloat(EffectsVolumeKey, 0.8f);
            set
            {
                PlayerPrefs.SetFloat(EffectsVolumeKey, Mathf.Clamp01(value));
                if (instance != null) instance.effects.volume = EffectsVolume;
            }
        }

        public static void Init(AudioLibrary audioLibrary)
        {
            library = audioLibrary;
            cache.Clear();
        }

        void Awake()
        {
            instance = this;
            music = gameObject.AddComponent<AudioSource>();
            music.loop = true;
            music.playOnAwake = false;
            music.volume = MusicVolume;
            effects = gameObject.AddComponent<AudioSource>();
            effects.playOnAwake = false;
            effects.volume = EffectsVolume;
            rain = gameObject.AddComponent<AudioSource>();
            rain.loop = true;
            rain.playOnAwake = false;
            rain.volume = 0f;
        }

        void Update()
        {
            // Sanft ein- und ausblenden.
            rain.volume = Mathf.MoveTowards(rain.volume, raining ? EffectsVolume * 0.6f : 0f, Time.unscaledDeltaTime * 0.6f);
            if (!raining && rain.volume <= 0f && rain.isPlaying) rain.Stop();
        }

        /// <summary>Regenrauschen an oder aus.</summary>
        public static void SetRain(bool on)
        {
            if (instance == null || instance.raining == on) return;
            instance.raining = on;
            if (!on) return;
            instance.rain.clip = Get(Sfx.Rain);
            instance.rain.Play();
        }

        void Start()
        {
            music.clip = Get(Sfx.Music);
            music.Play();
        }

        void OnDestroy()
        {
            if (instance == this) instance = null;
            PlayerPrefs.Save();
        }

        public static void Play(string key)
        {
            if (instance == null) return;
            instance.effects.PlayOneShot(Get(key));
        }

        static AudioClip Get(string key)
        {
            if (cache.TryGetValue(key, out var clip) && clip != null) return clip;

            if (library != null)
            {
                var field = typeof(AudioLibrary).GetField(key);
                clip = field?.GetValue(library) as AudioClip;
            }
            if (clip == null) clip = PlaceholderSounds.CreateClip(key);

            cache[key] = clip;
            return clip;
        }
    }
}
