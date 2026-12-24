using System.IO;
using System.IO.Compression;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace TwoMoons.EditorTools
{
    /// <summary>
    /// Menü „TwoMoons → Web-Build erstellen“: aktualisiert erst alles, setzt die Web-Einstellungen, baut das Spiel für den Browser
    /// und packt alles als ZIP zum Hochladen auf itch.io.
    /// </summary>
    public static class WebBuild
    {
        const string OutputFolder = "Builds/Web";
        const string ZipPath = "Builds/TwoMoons-Web.zip";
        const string PendingKey = "TwoMoons.WebBuildPending";

        [MenuItem("TwoMoons/Web-Build erstellen (für itch.io)", priority = 20)]
        public static void Build()
        {
            if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.WebGL, BuildTarget.WebGL))
            {
                EditorUtility.DisplayDialog("TwoMoons – Web-Build",
                    "Das Web-Modul fehlt noch.\n\n" +
                    "Unity Hub öffnen → Installs → bei deiner Unity-Version auf das Zahnrad → Add modules → " +
                    "„Web Build Support“ anhaken → Install. Danach Unity neu starten.",
                    "OK");
                return;
            }

            // Steht der Editor noch auf Mac/PC, wirft Unity die Shader nach den falschen Regeln weg und alle 3D-Modelle fehlen im Browser.
            if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.WebGL)
            {
                if (!EditorUtility.DisplayDialog("TwoMoons – Web-Build",
                        "Unity stellt das Projekt zuerst auf „Web“ um. Das dauert beim ersten Mal länger. Danach startet der Build von selbst.",
                        "Weiter", "Abbrechen")) return;
                if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
                SessionState.SetBool(PendingKey, true);
                if (EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.WebGL, BuildTarget.WebGL))
                {
                    ContinueAfterSwitch();
                    return;
                }
                SessionState.EraseBool(PendingKey);
                EditorUtility.DisplayDialog("TwoMoons – Web-Build",
                    "Die Umstellung auf „Web“ hat nicht geklappt. Details stehen in der Console.", "OK");
                return;
            }

            // Vorher automatisch alles aktualisieren (Bilder, Sounds, Szene) – dann ist der Build immer auf dem neuesten Stand.
            if (!ChapterOneSetup.PrepareProject(false)) return;

            var scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray();

            // Einstellungen, mit denen der Build auf itch.io, GitHub Pages und Netlify ohne Zusatzaufwand läuft.
            PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Gzip;
            PlayerSettings.WebGL.decompressionFallback = true;
            PlayerSettings.defaultWebScreenWidth = 1280;
            PlayerSettings.defaultWebScreenHeight = 720;
            PlayerSettings.runInBackground = true;
            if (string.IsNullOrEmpty(PlayerSettings.productName) || PlayerSettings.productName == "TwoMoons-Temp")
                PlayerSettings.productName = "TwoMoons";

            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = scenes,
                locationPathName = OutputFolder,
                target = BuildTarget.WebGL,
                options = BuildOptions.None,
            });

            if (report.summary.result != UnityEditor.Build.Reporting.BuildResult.Succeeded)
            {
                EditorUtility.DisplayDialog("TwoMoons – Web-Build",
                    $"Der Build hat nicht geklappt ({report.summary.result}). Details stehen in der Console.", "OK");
                return;
            }

            if (File.Exists(ZipPath)) File.Delete(ZipPath);
            ZipFile.CreateFromDirectory(OutputFolder, ZipPath);
            EditorUtility.RevealInFinder(ZipPath);

            EditorUtility.DisplayDialog("TwoMoons – Web-Build",
                "Fertig!\n\n" +
                $"Hochladen auf itch.io: die Datei {ZipPath} nehmen, als „HTML“-Projekt hochladen und " +
                "„This file will be played in the browser“ anhaken.\n\n" +
                "Hinweis: Die index.html funktioniert nicht per Doppelklick – sie braucht einen Webserver wie itch.io.",
                "OK");
        }

        /// <summary>Baut nach der Umstellung auf Web weiter; Unity lädt dabei alle Skripte neu, deshalb der Merker in SessionState.</summary>
        [InitializeOnLoadMethod]
        static void ContinueAfterSwitch()
        {
            if (!SessionState.GetBool(PendingKey, false)) return;
            EditorApplication.delayCall += () =>
            {
                if (EditorApplication.isCompiling || EditorApplication.isUpdating)
                {
                    ContinueAfterSwitch();
                    return;
                }
                if (!SessionState.GetBool(PendingKey, false)) return;
                SessionState.EraseBool(PendingKey);
                if (EditorUserBuildSettings.activeBuildTarget == BuildTarget.WebGL) Build();
            };
        }
    }
}
