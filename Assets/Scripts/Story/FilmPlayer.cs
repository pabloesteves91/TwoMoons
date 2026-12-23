using UnityEngine;
using UnityEngine.Video;

namespace TwoMoons
{
    /// <summary>
    /// Spielt die Zwischenfilme aus StreamingAssets/Film (erzeugt mit Vorlagen/blender/film.py).
    /// Zwei Abspieler: Einer läuft, der andere lädt schon die nächste Einstellung, damit der Schnitt sofort sitzt.
    /// </summary>
    public class FilmPlayer
    {
        readonly VideoPlayer[] players = new VideoPlayer[2];
        readonly string[] films = new string[2];
        int current = -1;
        float shownSince;

        /// <summary>Ein Video ließ sich nicht abspielen: Dann zeichnet der CutscenePlayer seine gemalte Szene.</summary>
        public bool Failed { get; private set; }

        public Texture Texture => current >= 0 && !Failed ? players[current].texture : null;

        /// <summary>Sekunden seit dem letzten Schnitt.</summary>
        public float ShotTime => Time.unscaledTime - shownSince;

        public FilmPlayer(GameObject host)
        {
            for (int i = 0; i < players.Length; i++)
            {
                var player = players[i] = host.AddComponent<VideoPlayer>();
                player.playOnAwake = false;
                player.source = VideoSource.Url;
                player.renderMode = VideoRenderMode.APIOnly;
                player.audioOutputMode = VideoAudioOutputMode.None;
                player.timeUpdateMode = VideoTimeUpdateMode.UnscaledGameTime;
                player.isLooping = false;
                player.errorReceived += (_, message) =>
                {
                    Debug.LogWarning($"Zwischenfilm nicht abspielbar, die gemalte Szene springt ein: {message}");
                    Failed = true;
                };
            }
        }

        /// <summary>Jedes Bild aufrufen: zeigt <paramref name="film"/>, sobald er geladen ist, und lädt danach <paramref name="next"/> vor.</summary>
        public void Show(string film, string next)
        {
            if (Failed) return;
            if (current < 0 || films[current] != film)
            {
                int slot = current == 0 ? 1 : 0;
                Load(slot, film);
                var player = players[slot];
                if (player.isPrepared && !player.isPlaying && player.frame <= 0) player.Play();
                // Erst umschalten, wenn wirklich ein Bild da ist – bis dahin bleibt die alte Einstellung stehen.
                if (!player.isPrepared || player.frame < 0) return;
                current = slot;
                shownSince = Time.unscaledTime;
            }
            if (next != null && next != film) Load(1 - current, next);
        }

        void Load(int slot, string film)
        {
            if (films[slot] == film) return;
            films[slot] = film;
            players[slot].Stop();
            players[slot].url = $"{Application.streamingAssetsPath}/Film/{film}.mp4";
            players[slot].Prepare();
        }

        public void Stop()
        {
            current = -1;
            for (int i = 0; i < players.Length; i++)
            {
                films[i] = null;
                players[i].Stop();
            }
        }
    }
}
