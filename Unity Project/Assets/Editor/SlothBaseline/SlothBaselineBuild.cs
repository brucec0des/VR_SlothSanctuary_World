// Sloth Sanctuary isolated baseline harness.
// Runs the Creator SDK build checklist and the SDK's own scene bundle build path
// (BasisBundleBuild.SceneBundleBuild, as the Builder window's World tab calls it)
// unattended, and writes evidence to <project>/BaselineEvidence. No upload, no sign-in.
//
// Unity -batchmode -projectPath <proj> -buildTarget Android \
//   -executeMethod SlothBaselineBuild.Run -logFile <log> [-slothScene Assets/...unity] [-slothTargets Android,StandaloneWindows64]
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text;
using System.Threading.Tasks;
using BS.SDKEditor.BuildChecks;
using UnityEditor;
using UnityEditor.PackageManager;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class SlothBaselineBuild
{
    static readonly StringBuilder Report = new StringBuilder();
    static Task<int> s_Task;
    static DateTime s_Start;

    static string Arg(string name, string fallback)
    {
        var args = Environment.GetCommandLineArgs();
        int i = Array.IndexOf(args, name);
        return i >= 0 && i + 1 < args.Length ? args[i + 1] : fallback;
    }

    static string EvidenceDir => Path.Combine(Path.GetDirectoryName(Application.dataPath), "BaselineEvidence");

    static void Line(string s)
    {
        Report.AppendLine(s);
        Debug.Log("[SlothBaseline] " + s);
    }

    public static void Run()
    {
        Directory.CreateDirectory(EvidenceDir);
        s_Start = DateTime.UtcNow;
        EditorApplication.LockReloadAssemblies();
        s_Task = RunAsync();
        EditorApplication.update += Poll;
    }

    static void Poll()
    {
        if (s_Task == null || !s_Task.IsCompleted) return;
        EditorApplication.update -= Poll;
        int code = 1;
        if (s_Task.IsFaulted) Line("EXCEPTION " + s_Task.Exception);
        else code = s_Task.Result;
        Line($"Elapsed {(DateTime.UtcNow - s_Start).TotalSeconds:F1} s, exit {code}");
        File.WriteAllText(Path.Combine(EvidenceDir, Arg("-slothReport", "baseline_report.txt")), Report.ToString());
        EditorApplication.UnlockReloadAssemblies();
        EditorApplication.Exit(code);
    }

    static async Task<int> RunAsync()
    {
        string scene = Arg("-slothScene", "Assets/Scenes/SampleScene.unity");
        var targets = Arg("-slothTargets", "Android,StandaloneWindows64").Split(',')
            .Select(t => (BuildTarget)Enum.Parse(typeof(BuildTarget), t.Trim())).ToList();
        Line($"Unity {Application.unityVersion}; active target {EditorUserBuildSettings.activeBuildTarget}; scene {scene}; targets {string.Join(",", targets)}");
        Line($"Graphics APIs Android: {string.Join(",", PlayerSettings.GetGraphicsAPIs(BuildTarget.Android))}; color space {PlayerSettings.colorSpace}");
        Line($"Render pipeline: {UnityEngine.Rendering.GraphicsSettings.defaultRenderPipeline?.name} ; quality RP: {QualitySettings.renderPipeline?.name}");

        string variant = Arg("-slothVariant", null);
        if (variant != null)
        {
            string lighting = Arg("-slothLighting", "Day");
            SlothSanctuary.EditorTools.Q3TerraceSetup.ApplyVariant(lighting, variant);
            SlothSanctuary.EditorTools.Q3TerraceSetup.Capture(lighting, variant);
            Line($"Applied and captured {lighting} / {variant}");
        }

        // 1. Package resolution as the Package Manager sees it.
        var list = Client.List(true, true);
        while (!list.IsCompleted) await Task.Delay(100);
        if (list.Status == StatusCode.Success)
        {
            var sb = new StringBuilder("name,version,source,resolvedPath\n");
            foreach (var p in list.Result.OrderBy(p => p.name))
            {
                sb.AppendLine($"{p.name},{p.version},{p.source},{p.resolvedPath}");
                foreach (var e in p.errors) Line($"PACKAGE ERROR {p.name}: {e.message}");
                if (p.name == "com.unity.render-pipelines.universal" || p.name == "com.sidequest.creator-sdk" || p.name.StartsWith("com.basis"))
                    Line($"Package {p.name} {p.version} ({p.source})");
            }
            File.WriteAllText(Path.Combine(EvidenceDir, "packages_resolved.csv"), sb.ToString());
        }
        else Line("Package list failed: " + list.Error?.message);

        // 2. SDK build checklist, unattended rules (any error blocks).
        var checklist = BuildChecklist.Run(scene, targets.ToArray(), true);
        BuildChecklist.Log(checklist);
        var cl = new StringBuilder();
        foreach (var issue in checklist.Issues) cl.AppendLine($"{issue.Severity}\t{issue}");
        cl.AppendLine("SUMMARY\t" + checklist.Summary + $"\tBlocksBatch={checklist.BlocksBatch}\tBlocksInteractive={checklist.BlocksInteractive}");
        File.WriteAllText(Path.Combine(EvidenceDir, Path.GetFileNameWithoutExtension(Arg("-slothReport", "baseline_report.txt")).Replace("report", "checklist") + ".tsv"), cl.ToString());
        Line("Checklist: " + checklist.Summary + $" (interactive blockers {checklist.Blockers.Count()})");
        if (checklist.BlocksInteractive)
        {
            Line("Checklist has hard blockers; the SDK would refuse to build.");
            return 2;
        }
        if (checklist.BlocksBatch)
            Line("Checklist has overridable errors; recording them and building anyway, as 'Build anyway' would.");

        // 3. The SDK's own scene bundle build path (mirrors BuilderWindow.BuildSpaceBeeBundles).
        string outName = Arg("-slothOut", "asset.world");
        return await BuildScene(scene, targets, outName);
    }

    static async Task<int> BuildScene(string scenePath, List<BuildTarget> targets, string outName)
    {
        var settings = AssetDatabase.LoadAssetAtPath<BasisAssetBundleObject>(BasisAssetBundleObject.AssetBundleObject);
        if (settings == null) { Line("Basis settings asset missing"); return 3; }
        string origSettingsPath = BasisAssetBundleObject.AssetBundleObject;
        const string tempSettings = "Assets/__GreenfieldSpaceBuildSettings.asset";
        var quiet = UnityEngine.Object.Instantiate(settings);
        quiet.OpenFolderOnDisc = false;
        AssetDatabase.DeleteAsset(tempSettings);
        AssetDatabase.CreateAsset(quiet, tempSettings);
        BasisAssetBundleObject.AssetBundleObject = tempSettings;

        var sdkEditor = typeof(BuildChecklist).Assembly;
        var processor = sdkEditor.GetType("CustomSceneProcessor");
        var beeFlag = processor.GetField("isBuildingSceneBee", BindingFlags.Public | BindingFlags.Static);
        string markerName = (string)processor.GetField("SceneBeeBuildMarkerName").GetValue(null);
        var builderWindow = sdkEditor.GetType("BuilderWindow");
        var inProgress = builderWindow?.GetField("SceneBundleBuildInProgress", BindingFlags.NonPublic | BindingFlags.Static);

        string projectRoot = Path.GetDirectoryName(Application.dataPath);
        string outRoot = Path.IsPathRooted(quiet.AssetBundleDirectory) ? quiet.AssetBundleDirectory
            : Path.GetFullPath(Path.Combine(projectRoot, quiet.AssetBundleDirectory));
        const string descriptionName = "SlothSanctuaryBaseline";
        string webRoot = Path.Combine(projectRoot, "Assets", "WebRoot");
        int code = 4;
        // Basis switches to Mono for the bundle build, which drops ARM64; restore both as the SDK's object builder does.
        var androidArch = PlayerSettings.Android.targetArchitectures;
        var backends = new[] { UnityEditor.Build.NamedBuildTarget.Android, UnityEditor.Build.NamedBuildTarget.Standalone }
            .Select(t => (t, b: PlayerSettings.GetScriptingBackend(t))).ToList();
        var sw = System.Diagnostics.Stopwatch.StartNew();
        try
        {
            EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
            var markerGo = GameObject.Find(markerName) ?? new GameObject(markerName);
            var marker = markerGo.GetComponent<BasisProp>() ?? markerGo.AddComponent<BasisProp>();
            marker.BasisBundleDescription = new BasisBundleDescription { AssetBundleName = descriptionName };
            beeFlag.SetValue(null, true);
            inProgress?.SetValue(null, true);
            bool ok; string message;
            try
            {
                (ok, message) = await BasisBundleBuild.SceneBundleBuild("", marker, targets, true, BS.GreenfieldBundleCrypto.Password);
            }
            finally
            {
                beeFlag.SetValue(null, false);
                inProgress?.SetValue(null, false);
            }
            Line($"SceneBundleBuild ok={ok} message={message} in {sw.Elapsed.TotalSeconds:F1} s");
            if (ok)
            {
                string beeFolder = Path.Combine(outRoot, BasisBundleBuild.MakeSafeFolderName(descriptionName));
                string bee = Directory.Exists(beeFolder)
                    ? Directory.GetFiles(beeFolder, "*" + quiet.BasisEncryptedExtension).OrderByDescending(File.GetLastWriteTimeUtc).FirstOrDefault()
                    : null;
                if (bee != null)
                {
                    // Variant builds go to Builds/ (ignored by Git) so WebRoot keeps only what the Builder uploads.
                    string dest = outName == "asset.world" ? webRoot : Path.Combine(projectRoot, "Builds", "Q3_Variants");
                    Directory.CreateDirectory(dest);
                    File.Copy(bee, Path.Combine(dest, outName), true);
                    Line($"{outName} {new FileInfo(bee).Length} bytes, build id {Path.GetFileNameWithoutExtension(bee)}");
                    foreach (var f in Directory.GetFiles(beeFolder, quiet.ProtectedPasswordFileName + "*.txt")) File.Delete(f);
                    foreach (var f in Directory.GetFiles(beeFolder)) Line($"  output {Path.GetFileName(f)} {new FileInfo(f).Length}");
                    code = 0;
                }
                else Line("No .BEE produced in " + beeFolder);
            }
        }
        catch (Exception e) { Line("Build exception: " + e); }
        finally
        {
            try
            {
                // As BuilderWindow.BuildSpaceBeeBundles does: reopen, strip the marker, save.
                var s = EditorSceneManager.OpenScene(scenePath, OpenSceneMode.Single);
                var leftover = GameObject.Find(markerName);
                if (leftover != null) { UnityEngine.Object.DestroyImmediate(leftover); EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s); Line("Removed build marker from " + scenePath); }
            }
            catch (Exception e) { Line("Marker cleanup: " + e.Message); }
            BasisAssetBundleObject.AssetBundleObject = origSettingsPath;
            AssetDatabase.DeleteAsset(tempSettings);
            foreach (var (t, b) in backends)
                if (PlayerSettings.GetScriptingBackend(t) != b) { Line($"Restored {t.TargetName} scripting backend -> {b}"); PlayerSettings.SetScriptingBackend(t, b); AssetDatabase.SaveAssets(); }
            if (PlayerSettings.Android.targetArchitectures != androidArch) { Line($"Restored Android architectures {PlayerSettings.Android.targetArchitectures} -> {androidArch}"); PlayerSettings.Android.targetArchitectures = androidArch; AssetDatabase.SaveAssets(); }
        }
        return code;
    }
}
