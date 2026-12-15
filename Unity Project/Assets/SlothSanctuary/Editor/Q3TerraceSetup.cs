// Builds the isolated Q3-07 rill terrace test scene from the Q3-07 exchange assets and records
// what Unity actually imported. Batch entry points:
//   SlothSanctuary.EditorTools.Q3TerraceSetup.BuildScene     (materials, scene, colliders, validation)
//   SlothSanctuary.EditorTools.Q3TerraceSetup.ApplyVariantCli (-slothLighting Day|Night -slothVariant <name>)
// Variants follow Water/Water_Runs.csv: Mobile, PBR_NoProbe, PBR_Probe, PBR_Probe_Glints.
// Everything uses stock BS/Mobile shaders and SDK components; no runtime C# is added to the world.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using BS;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace SlothSanctuary.EditorTools
{
    public static partial class Q3TerraceSetup
    {
        const string Root = Q3TerraceImport.Root;
        const string MatDir = Root + "Materials/";
        public const string ScenePath = "Assets/SlothSanctuary/Scenes/Q3_Terrace_Test.unity";
        public const string TerraceFbx = Root + "Water/Exchange/Q3_Terrace.fbx";
        const string CollisionsFbx = Root + "Water/Exchange/Q3_Collisions.fbx";
        const string GlintsFbx = Root + "Water/Exchange/Q3_Optional_Glints.fbx";
        const int WaterLayer = 4;      // Unity built-in Water: walkable for movement, excluded from the probe capture
        const int InvisibleLayer = 21; // SDK Invisible: solid, hidden, stops teleport

        public static readonly string[] Variants = { "Mobile", "PBR_NoProbe", "PBR_Probe", "PBR_Probe_Glints" };

        static string EvidenceDir => Path.Combine(Path.GetDirectoryName(Application.dataPath), "BaselineEvidence");

        // ---------- Water_Settings.json (Q3-07) and baseline Materials.json, as authored ----------
        struct Slot
        {
            public string Shader; public MobileShaders.RenderMode Mode; public string BaseMap, BumpMap, EmissionMap;
            public bool VertexColor; public float BumpScale, Smoothness; public Vector2 Scroll;
            public Color Day, Night, EmitDay, EmitNight; public bool Reflect, TwoSided;
        }

        static Color Lin(float r, float g, float b, float a = 1) => new Color(r, g, b, a); // values are linear already

        static Dictionary<string, Slot> Slots() => new Dictionary<string, Slot>
        {
            ["MAT_Q3_Surface"] = new Slot { Shader = MobileShaders.PBR, Mode = MobileShaders.RenderMode.Transparent, BaseMap = "TEX_Q3_Skin", BumpMap = "TEX_Q3_RippleN",
                BumpScale = 1.17f, Smoothness = 0.885f, Reflect = true, Day = Lin(0.88f, 0.89f, 0.84f, 0.68f), Night = Lin(0.33f, 0.48f, 0.65f, 0.59f) },
            // Two-sided: most of the pool and spa lining floors are exported facing down, so with back-face culling
            // the floor vanished and the eye saw through to the dark ground below. Unlit ignores normals.
            ["MAT_Q3_Interior"] = new Slot { Shader = MobileShaders.Unlit, Mode = MobileShaders.RenderMode.Opaque, BaseMap = "TEX_Q3_Soft", VertexColor = true, TwoSided = true,
                Scroll = new Vector2(0.018f, -0.012f), Day = Lin(0.98f, 1.0f, 0.87f), Night = Lin(0.13f, 0.6f, 0.87f) },
            ["MAT_Q3_Runoff"] = new Slot { Shader = MobileShaders.Unlit, Mode = MobileShaders.RenderMode.Opaque, BaseMap = "TEX_Q3_Flow", VertexColor = true, TwoSided = true,
                Scroll = new Vector2(0.004f, 0.34f), Day = Lin(0.84f, 1.0f, 0.98f), Night = Lin(0.09f, 0.54f, 0.78f) },
            ["MAT_Q3_Falls"] = new Slot { Shader = MobileShaders.Unlit, Mode = MobileShaders.RenderMode.Opaque, BaseMap = "TEX_Q3_Flow", VertexColor = true, TwoSided = true,
                Scroll = new Vector2(0.002f, 0.49f), Day = Lin(0.91f, 0.95f, 0.96f), Night = Lin(0.071f, 0.33f, 0.49f) },
            ["MAT_Q3_Ports"] = new Slot { Shader = MobileShaders.StandardLit, Mode = MobileShaders.RenderMode.Opaque, VertexColor = true, Smoothness = 0.56f,
                Day = Lin(0.27f, 0.48f, 0.53f), Night = Lin(0.16f, 0.56f, 0.74f), EmitDay = Lin(0.012f, 0.068f, 0.072f), EmitNight = Lin(0.16f, 2.3f, 3.1f) },
            ["MAT_Q3_Glimmer"] = new Slot { Shader = MobileShaders.Unlit, Mode = MobileShaders.RenderMode.Transparent, BaseMap = "TEX_Q3_Glints",
                Scroll = new Vector2(-0.021f, 0.017f), Day = Lin(0.87f, 0.98f, 1.0f, 0.44f), Night = Lin(0.21f, 0.61f, 0.93f, 0.29f) },
            // Baseline bindings (Forest_Rooms_v1/Mobile/Integration/Materials.json): emission strength Day/Night, roughness.
            ["MAT_Mobile_Lodge"] = Shared(1.26f, 8.0f, 0.45f),
            ["MAT_Mobile_Cliff"] = Shared(0.085f, 3.3f, 0.76f),
            // "Original mobile reference" water surface for Water_Runs.csv row 1 and 5.
            ["MAT_Mobile_Water"] = Shared(0.15f, 2.6f, 0.14f),
            // Seedwing section (same Materials.json): the bridge has no normal map, foliage is two-sided.
            ["MAT_Mobile_Bridge"] = Shared(1.45f, 6.0f, 0.5f, normal: false),
            ["MAT_Mobile_Seat"] = Shared(0.16f, 3.0f, 0.48f),
            ["MAT_Mobile_Forest"] = Shared(0.085f, 3.3f, 0.55f, twoSided: true),
        };

        // Integration notes: normal map at about 0.62 strength, smoothness = 1 - roughness, metallic 0.
        static Slot Shared(float emitDay, float emitNight, float roughness, bool normal = true, bool twoSided = false) => new Slot
        {
            Shader = MobileShaders.StandardLit, Mode = MobileShaders.RenderMode.Opaque, BaseMap = "TEX_Surface", BumpMap = normal ? "TEX_Normal" : null, EmissionMap = "TEX_Light",
            VertexColor = true, BumpScale = 0.62f, Smoothness = 1 - roughness, Day = Color.white, Night = Color.white, TwoSided = twoSided,
            EmitDay = Color.white * emitDay, EmitNight = Color.white * emitNight,
        };

        static Texture2D Tex(string name)
        {
            if (string.IsNullOrEmpty(name)) return null;
            string guid = AssetDatabase.FindAssets(name + " t:Texture2D", new[] { Root.TrimEnd('/') })
                .FirstOrDefault(g => Path.GetFileNameWithoutExtension(AssetDatabase.GUIDToAssetPath(g)) == name);
            if (guid == null) throw new Exception("Missing texture " + name);
            return AssetDatabase.LoadAssetAtPath<Texture2D>(AssetDatabase.GUIDToAssetPath(guid));
        }

        static Material MaterialFor(string slot, string lighting)
        {
            Directory.CreateDirectory(MatDir + lighting);
            string path = $"{MatDir}{lighting}/{slot}_{lighting}.mat";
            var s = Slots()[slot];
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null) { mat = new Material(Shader.Find(s.Shader)); AssetDatabase.CreateAsset(mat, path); }
            mat.shader = Shader.Find(s.Shader);
            bool day = lighting == "Day";
            mat.SetFloat("_RenderMode", (float)s.Mode);
            mat.SetFloat("_Cull", s.TwoSided ? 0 : 2);
            mat.SetColor("_BaseColor", day ? s.Day : s.Night);
            mat.SetFloat("_VertexColor", s.VertexColor ? 1 : 0);
            if (s.BaseMap != null) mat.SetTexture("_BaseMap", Tex(s.BaseMap));
            if (mat.HasProperty("_BumpMap") && s.BumpMap != null) { mat.SetTexture("_BumpMap", Tex(s.BumpMap)); mat.SetFloat("_BumpScale", s.BumpScale); }
            if (mat.HasProperty("_Smoothness")) mat.SetFloat("_Smoothness", s.Smoothness);
            if (mat.HasProperty("_Metallic")) mat.SetFloat("_Metallic", 0);
            if (mat.HasProperty("_EnvironmentReflections")) mat.SetFloat("_EnvironmentReflections", s.Reflect ? 1 : 0);
            if (mat.HasProperty("_SpecularHighlights")) mat.SetFloat("_SpecularHighlights", 1);
            if (mat.HasProperty("_ScrollSpeed")) mat.SetVector("_ScrollSpeed", new Vector4(s.Scroll.x, s.Scroll.y, 0, 0));
            if (mat.HasProperty("_EmissionColor"))
            {
                mat.SetColor("_EmissionColor", day ? s.EmitDay : AmberNight && AmberSlots.Contains(slot) ? AmberEmission(s.EmitNight) : s.EmitNight);
                if (s.EmissionMap != null) mat.SetTexture("_EmissionMap", Tex(s.EmissionMap));
                mat.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None; // no emissive light baked into a fixed lightmap
            }
            mat.SetFloat("_QueueOffset", slot == "MAT_Q3_Glimmer" ? 1 : 0); // glints draw after the skin
            MobileShaders.SetupKeywordsAndRenderState(mat);
            EditorUtility.SetDirty(mat);
            return mat;
        }

        // ---------- Scene ----------
        public static void BuildScene()
        {
            try { BuildSceneInternal(); EditorApplication.Exit(0); }
            catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
        }

        static void BuildSceneInternal()
        {
            AssetDatabase.Refresh();
            foreach (var l in new[] { "Day", "Night" }) foreach (var s in Slots().Keys) MaterialFor(s, l);
            AssetDatabase.SaveAssets();
            RemapModelMaterials(TerraceFbx, "Day");
            RemapModelMaterials(GlintsFbx, "Day");

            Directory.CreateDirectory(Path.GetDirectoryName(ScenePath));
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var root = new GameObject("Q3_Terrace_Test");
            var terrace = Instantiate(TerraceFbx, root.transform);
            var glints = Instantiate(GlintsFbx, root.transform);
            var cols = Instantiate(CollisionsFbx, root.transform);
            RemapModelMaterials(SeedwingFbx, "Day");
            var seedRoot = new GameObject("Seedwing_Section"); seedRoot.transform.SetParent(root.transform); seedRoot.transform.position = SeedwingOffset;
            var seed = Instantiate(SeedwingFbx, seedRoot.transform);
            var scols = Instantiate(SeedwingCollisionsFbx, seedRoot.transform);
            string validation = Validate(terrace, glints, cols, seed, scols); // import fidelity, before any test-rig change
            foreach (var t in terrace.GetComponentsInChildren<Transform>()) GameObjectUtility.SetStaticEditorFlags(t.gameObject, StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccluderStatic | StaticEditorFlags.OccludeeStatic | StaticEditorFlags.ReflectionProbeStatic);
            foreach (var n in new[] { "ENV_06_rainwater_skin", "ENV_06_spa_water" }) SetLayer(Find(terrace, n), WaterLayer);
            foreach (var r in glints.GetComponentsInChildren<Renderer>()) r.gameObject.layer = WaterLayer;
            glints.SetActive(false);

            var report = new StringBuilder();
            ConfigureCollisions(cols, report);
            ConfigureCollisions(scols, report);
            report.Append(JoinSeedwing(root, terrace, cols, seed, scols));
            report.Append(FixPoolRim(terrace));
            report.Append(MakeNightLining(terrace));

            // Sun / moon: one realtime directional light is the shaders' per-pixel main light.
            var sun = new GameObject("Main_Light").AddComponent<Light>();
            sun.type = LightType.Directional; sun.shadows = LightShadows.None; sun.transform.SetParent(root.transform);
            sun.lightmapBakeType = LightmapBakeType.Realtime;

            // One baked probe covering both basins, water excluded from its capture.
            var skin = Find(terrace, "ENV_06_rainwater_skin").GetComponent<Renderer>().bounds;
            var spa = Find(terrace, "ENV_06_spa_water").GetComponent<Renderer>().bounds;
            var both = skin; both.Encapsulate(spa); both.Expand(new Vector3(1.0f, 3.0f, 1.0f));
            var probe = new GameObject("RP_Q3_Basins").AddComponent<ReflectionProbe>();
            probe.transform.SetParent(root.transform);
            probe.transform.position = both.center + Vector3.up * 0.8f;
            probe.size = both.size; probe.boxProjection = true; probe.mode = ReflectionProbeMode.Baked;
            probe.resolution = 128; probe.hdr = false; probe.cullingMask = ~(1 << WaterLayer);
            probe.clearFlags = ReflectionProbeClearFlags.SolidColor; probe.importance = 1;

            // The pool has no support mesh in Q3_Collisions; the carved bowl stops a player who steps in
            // from falling out of the world. Its surface is below the water, so nothing solid lies over the pool.
            // The inward-facing Rill lining is used rather than the outward-facing bowl shell, so downward
            // ground queries (which skip back faces) find it.
            foreach (var n in new[] { "ENV_06_Rill_Lining", "ENV_06_carved_pool_bowl" })
            {
                var bowl = Find(terrace, n);
                var bowlCol = bowl.AddComponent<MeshCollider>(); bowlCol.sharedMesh = DoubleSided(bowl.GetComponent<MeshFilter>().sharedMesh);
                Physics.SyncTransforms();
                var c = Find(terrace, "ENV_06_rainwater_skin").GetComponent<Renderer>().bounds.center;
                bool found = bowlCol.Raycast(new Ray(c + Vector3.up * 2, Vector3.down), out var h, 30f);
                report.AppendLine($"  {n}: candidate pool-floor support, downward query {(found ? "hits at y=" + h.point.y.ToString("F3", CultureInfo.InvariantCulture) : "misses (faces point away)")}");
                if (found) { report.AppendLine($"  {n}: kept as pool-floor support (test rig decision)"); break; }
                UnityEngine.Object.DestroyImmediate(bowlCol);
            }
            Physics.SyncTransforms();
            report.AppendLine(CloseOpenEdges(root, cols));
            report.Append(SpaInterior(terrace));
            report.Append(BuildSwings(root, seed));
            report.Append(BuildHammocks(root, seed, scols));
            report.Append(BuildAmberRig(root));

            var spawn = new GameObject("Spawn_Deck");
            spawn.transform.SetParent(root.transform);
            spawn.AddComponent<BSSpawn>();
            PlaceSpawn(spawn.transform, cols);

            report.Append(NavCheck(root, spawn.transform));
            report.Insert(0, validation);
            EditorSceneManager.SaveScene(scene, ScenePath);
            ApplyVariant("Day", "PBR_Probe");
            File.WriteAllText(Path.Combine(EvidenceDir, "q3_import_validation.txt"), report.ToString());
            Debug.Log("[Q3Terrace]\n" + report);
        }

        static void SetLayer(GameObject go, int layer) { foreach (var t in go.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = layer; }

        static GameObject Instantiate(string path, Transform parent)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path) ?? throw new Exception("Missing model " + path);
            var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, parent);
            return go;
        }

        static GameObject Find(GameObject root, string name) =>
            root.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == name)?.gameObject ?? throw new Exception("Missing node " + name);

        static void RemapModelMaterials(string path, string lighting)
        {
            var importer = (ModelImporter)AssetImporter.GetAtPath(path);
            var slots = Slots();
            foreach (var m in AssetDatabase.LoadAllAssetsAtPath(path).OfType<Material>().Select(m => m.name).Distinct().ToList())
            {
                string key = slots.ContainsKey(m) ? m : null;
                if (key == null) { Debug.LogWarning("[Q3Terrace] Unmapped FBX material " + m + " in " + path); continue; }
                importer.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), m), MaterialFor(key, lighting));
            }
            importer.SaveAndReimport();
        }

        // TEST.md step 3: renderers off, static walk and tread support, water volumes kept without solid colliders.
        static void ConfigureCollisions(GameObject cols, StringBuilder report)
        {
            report.AppendLine("Collisions:");
            foreach (var mf in cols.GetComponentsInChildren<MeshFilter>(true))
            {
                var go = mf.gameObject;
                var r = go.GetComponent<MeshRenderer>(); if (r) r.enabled = false;
                GameObjectUtility.SetStaticEditorFlags(go, 0);
                bool volume = go.name.Contains("_volume");
                if (volume)
                {
                    report.AppendLine($"  {go.name}: water volume kept, no collider (future trigger)");
                    continue;
                }
                var mc = go.AddComponent<MeshCollider>(); mc.sharedMesh = mf.sharedMesh; mc.convex = false;
                report.AppendLine($"  {go.name}: static mesh collider, {mf.sharedMesh.triangles.Length / 3} tris, layer {LayerMask.LayerToName(go.layer)}");
            }
        }

        static void PlaceSpawn(Transform spawn, GameObject cols)
        {
            var walk = Find(cols, "COL_06_walk").GetComponent<MeshCollider>();
            Physics.SyncTransforms();
            var b = walk.bounds;
            // Land on the deck, on the walk mesh, on the lodge side of the pool, facing the infinity edge.
            for (float z = b.min.z + 0.6f; z < b.max.z; z += 0.25f)
            {
                var o = new Vector3(b.center.x, b.max.y + 2f, z);
                if (walk.Raycast(new Ray(o, Vector3.down), out var hit, 5f))
                {
                    spawn.position = hit.point;
                    var edge = Find(cols, "COL_06_overflow_barrier").transform.position;
                    var dir = edge - hit.point; dir.y = 0;
                    if (dir.sqrMagnitude > 0.01f) spawn.rotation = Quaternion.LookRotation(dir.normalized, Vector3.up);
                    return;
                }
            }
            spawn.position = b.center;
        }

        // ---------- Variants (Day/Night x Water_Runs.csv rows) ----------
        // ---------- Menu: the eight Water_Runs.csv rows, in order ----------
        [MenuItem("Sloth Sanctuary/Q3 Terrace Test/1 Day - Mobile")] static void M1() => ApplyVariant("Day", "Mobile");
        [MenuItem("Sloth Sanctuary/Q3 Terrace Test/2 Day - PBR NoProbe")] static void M2() => ApplyVariant("Day", "PBR_NoProbe");
        [MenuItem("Sloth Sanctuary/Q3 Terrace Test/3 Day - PBR Probe")] static void M3() => ApplyVariant("Day", "PBR_Probe");
        [MenuItem("Sloth Sanctuary/Q3 Terrace Test/4 Day - PBR Probe Glints")] static void M4() => ApplyVariant("Day", "PBR_Probe_Glints");
        [MenuItem("Sloth Sanctuary/Q3 Terrace Test/5 Night - Mobile")] static void M5() => ApplyVariant("Night", "Mobile");
        [MenuItem("Sloth Sanctuary/Q3 Terrace Test/6 Night - PBR NoProbe")] static void M6() => ApplyVariant("Night", "PBR_NoProbe");
        [MenuItem("Sloth Sanctuary/Q3 Terrace Test/7 Night - PBR Probe")] static void M7() => ApplyVariant("Night", "PBR_Probe");
        [MenuItem("Sloth Sanctuary/Q3 Terrace Test/8 Night - PBR Probe Glints")] static void M8() => ApplyVariant("Night", "PBR_Probe_Glints");

        public static void ApplyVariantCli()
        {
            var args = Environment.GetCommandLineArgs();
            string Get(string n, string d) { int i = Array.IndexOf(args, n); return i >= 0 && i + 1 < args.Length ? args[i + 1] : d; }
            try { ApplyVariant(Get("-slothLighting", "Day"), Get("-slothVariant", "PBR_Probe")); EditorApplication.Exit(0); }
            catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
        }

        public static void ApplyVariant(string lighting, string variant)
        {
            if (lighting != "Day" && lighting != "Night") throw new ArgumentException("lighting must be Day or Night");
            if (!Variants.Contains(variant)) throw new ArgumentException("variant must be one of " + string.Join(", ", Variants));
            var scene = EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);
            var root = scene.GetRootGameObjects().First(g => g.name == "Q3_Terrace_Test");
            bool day = lighting == "Day";

            foreach (var r in root.GetComponentsInChildren<Renderer>(true))
            {
                var mats = r.sharedMaterials;
                for (int i = 0; i < mats.Length; i++)
                {
                    if (mats[i] == null) continue;
                    string slot = mats[i].name.Replace("_Day", "").Replace("_Night", "");
                    if (r.gameObject.layer == WaterLayer && r.name.StartsWith("ENV_")) // the two water skins
                        slot = variant == "Mobile" ? "MAT_Mobile_Water" : "MAT_Q3_Surface";
                    if (Slots().ContainsKey(slot)) mats[i] = MaterialFor(slot, lighting);
                }
                r.sharedMaterials = mats;
            }

            ApplyLining(root, lighting);
            var glints = root.transform.Cast<Transform>().First(t => t.name == "Q3_Optional_Glints").gameObject;
            glints.SetActive(variant == "PBR_Probe_Glints");
            var surface = MaterialFor("MAT_Q3_Surface", lighting);
            surface.SetFloat("_EnvironmentReflections", variant == "PBR_NoProbe" ? 0 : 1);

            var sun = root.transform.Find("Main_Light").GetComponent<Light>();
            var amber = root.transform.Find("NIGHT_Amber_Prototype"); if (amber) amber.gameObject.SetActive(!day && AmberNight);
            sun.color = day ? new Color(1.0f, 0.95f, 0.86f) : new Color(0.55f, 0.68f, 1.0f);
            sun.intensity = day ? 1.15f : 0.12f;
            sun.transform.rotation = day ? Quaternion.Euler(52, -35, 0) : Quaternion.Euler(38, 140, 0);

            RenderSettings.skybox = null;
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = day ? new Color(0.62f, 0.74f, 0.80f) : new Color(0.035f, 0.07f, 0.13f);
            RenderSettings.ambientEquatorColor = day ? new Color(0.46f, 0.53f, 0.42f) : new Color(0.025f, 0.05f, 0.07f);
            RenderSettings.ambientGroundColor = day ? new Color(0.22f, 0.20f, 0.15f) : new Color(0.01f, 0.015f, 0.02f);
            RenderSettings.fog = false;
            RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom; // never fall back to a bright default sky

            var probe = root.GetComponentInChildren<ReflectionProbe>(true);
            probe.gameObject.SetActive(variant != "PBR_NoProbe" && variant != "Mobile");
            probe.backgroundColor = day ? new Color(0.70f, 0.82f, 0.86f) : new Color(0.02f, 0.05f, 0.10f);
            AssetDatabase.SaveAssets();
            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);
            if (probe.gameObject.activeSelf)
            {
                string dir = "Assets/SlothSanctuary/Scenes/Q3_Terrace_Test";
                Directory.CreateDirectory(dir);
                string exr = $"{dir}/RP_Q3_Basins_{lighting}.exr";
                bool ok = Lightmapping.BakeReflectionProbe(probe, exr);
                AssetDatabase.ImportAsset(exr);
                probe.bakedTexture = AssetDatabase.LoadAssetAtPath<Texture>(exr);
                probe.customBakedTexture = probe.bakedTexture;
                probe.mode = ReflectionProbeMode.Custom;
                Debug.Log($"[Q3Terrace] Probe bake {lighting}: {ok} -> {exr}");
            }
            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);
            File.WriteAllText(Path.Combine(EvidenceDir, "active_variant.txt"), lighting + "," + variant + "\n");
            Debug.Log($"[Q3Terrace] Applied {lighting} / {variant}");
        }



        // ---------- Editor stills (Unity render of the scene, not a headset capture) ----------
        // -slothLighting Day|Night -slothVariant <name> [-slothTag <suffix>]: applies the variant, then renders the stills.
        public static void CaptureCli()
        {
            var args = Environment.GetCommandLineArgs();
            string Get(string n, string d) { int i = Array.IndexOf(args, n); return i >= 0 && i + 1 < args.Length ? args[i + 1] : d; }
            try { ApplyVariant(Get("-slothLighting", "Day"), Get("-slothVariant", "PBR_Probe")); Capture(Get("-slothLighting", "Day"), Get("-slothVariant", "PBR_Probe"), Get("-slothTag", "")); EditorApplication.Exit(0); }
            catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
        }

        public static void Capture(string lighting, string variant, string tag = "")
        {
            var scene = EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);
            var root = scene.GetRootGameObjects().First(g => g.name == "Q3_Terrace_Test");
            var spawn = root.transform.Find("Spawn_Deck");
            var t = root.GetComponentsInChildren<Renderer>(true);
            Vector3 C(string n) => t.First(r => r.name == n).bounds.center;
            Vector3 pool = C("ENV_06_rainwater_skin"), spa = C("ENV_06_spa_water"), edge = C("ENV_06_Infinity_flow");
            var views = new (string name, Vector3 eye, Vector3 look)[]
            {
                ("A_Spawn", spawn.position + Vector3.up * 1.6f, edge),
                ("B_SpaStair", spa + new Vector3(0.6f, 1.25f, 2.3f), pool + Vector3.down * 0.3f),
                ("C_Overflow", edge + new Vector3(1.5f, 1.9f, 1.2f), spa),
                ("D_Rim", pool + new Vector3(0, 0.9f, 3.5f), new Vector3(pool.x, pool.y, pool.z - 4.3f)),
                ("E_Bridge", BridgeEnd + new Vector3(-0.6f, 1.6f, -1.2f), BridgeStart + Vector3.up * 1.2f),
                ("F_Lounge", BridgeStart + new Vector3(0.2f, 1.6f, -0.6f), C("INT_Seedwing_Swing_A") + Vector3.down * 0.6f),
                ("G_Forest", BridgeStart + new Vector3(-1.5f, 1.6f, 1.0f), BridgeStart + new Vector3(8f, 4f, 12f)),
                ("H_Bar", Q3RevisionProbe.BarBox.center + new Vector3(-3.2f, 0.4f, 0.3f), Q3RevisionProbe.BarBox.center + Vector3.down * 0.2f),
                ("I_Seats", new Vector3(16.3f, 4.75f, 9.6f), new Vector3(15.0f, 3.6f, 13.2f)),
            };
            string dir = Path.Combine(EvidenceDir, "Screens"); Directory.CreateDirectory(dir);
            ShaderUtil.allowAsyncCompilation = false; // no placeholder shaders in the stills
            var camGo = new GameObject("TEMP_CaptureCamera"); var cam = camGo.AddComponent<Camera>();
            cam.fieldOfView = 90; cam.nearClipPlane = 0.05f; cam.farClipPlane = 400; cam.allowMSAA = true;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = lighting == "Day" ? new Color(0.70f, 0.82f, 0.86f) : new Color(0.02f, 0.05f, 0.10f);
            var rt = new RenderTexture(1600, 1200, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            cam.targetTexture = rt;
            camGo.transform.position = views[0].eye; camGo.transform.LookAt(views[0].look); cam.Render(); // warm-up frame
            foreach (var v in views)
            {
                camGo.transform.position = v.eye; camGo.transform.LookAt(v.look);
                cam.Render();
                RenderTexture.active = rt;
                var tex = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); tex.Apply();
                File.WriteAllBytes(Path.Combine(dir, $"{lighting}_{variant}{tag}_{v.name}.png"), tex.EncodeToPNG());
                UnityEngine.Object.DestroyImmediate(tex);
            }
            RenderTexture.active = null; cam.targetTexture = null;
            UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(camGo);
        }

        // ---------- Edge and fall analysis (TEST.md step 3: confirm open deck portals are closed) ----------
        public static void AnalyzeCollisionsCli()
        {
            try { File.WriteAllText(Path.Combine(EvidenceDir, "q3_collision_analysis.txt"), AnalyzeCollisions()); EditorApplication.Exit(0); }
            catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
        }

        public static string AnalyzeCollisions()
        {
            var scene = EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);
            Physics.SyncTransforms();
            var root = scene.GetRootGameObjects().First(g => g.name == "Q3_Terrace_Test");
            return ScanEdges(root, null);
        }

        // Closes every open border run of the walk mesh, except the pool rim, with a thin box on the SDK
        // Invisible layer (solid, hidden, stops teleport). These are test-rig closures for the isolated terrace,
        // grouped under TEST_Closures so they can be removed when the terrace joins the full loop.
        static string CloseOpenEdges(GameObject root, GameObject cols)
        {
            var parent = new GameObject("TEST_Closures"); parent.transform.SetParent(root.transform);
            var text = ScanEdges(root, parent.transform);
            Physics.SyncTransforms();
            return "Closures: " + parent.transform.childCount + " boxes\n" + text + "After closures:\n" + ScanEdges(root, null);
        }

        static string ScanEdges(GameObject root, Transform closeInto)
        {
            var walkGo = root.GetComponentsInChildren<MeshCollider>(true).First(c => c.name == "COL_06_walk");
            var mesh = walkGo.sharedMesh; var tf = walkGo.transform;
            var v = mesh.vertices; var idx = mesh.triangles;
            var edges = new Dictionary<(int, int), int>();
            var keyOf = new Func<int, int, (int, int)>((a, b) => a < b ? (a, b) : (b, a));
            // weld by position so split vertices do not create false borders
            var weld = new Dictionary<Vector3Int, int>(); var map = new int[v.Length];
            for (int i = 0; i < v.Length; i++) { var k = Vector3Int.RoundToInt(v[i] * 1000); if (!weld.TryGetValue(k, out map[i])) { weld[k] = i; map[i] = i; } }
            for (int t = 0; t < idx.Length; t += 3)
                for (int e = 0; e < 3; e++) { var k = keyOf(map[idx[t + e]], map[idx[t + (e + 1) % 3]]); edges[k] = edges.TryGetValue(k, out var c) ? c + 1 : 1; }
            var centroid = walkGo.bounds.center;
            var sb = new StringBuilder("Walk mesh border sampled every 0.25 m. OPEN = no wall within 0.8 m at 0.4 m or 1.1 m above the deck and no support within 1.2 m below.\n");
            var open = new List<Vector3>();
            int samples = 0, walled = 0, stepped = 0, rimOpen = 0;
            foreach (var kv in edges.Where(kv => kv.Value == 1))
            {
                Vector3 a = tf.TransformPoint(v[kv.Key.Item1]), b = tf.TransformPoint(v[kv.Key.Item2]);
                var along = b - a; float len = along.magnitude; if (len < 1e-4f) continue;
                var n = Vector3.Cross(Vector3.up, along / len).normalized;
                // outward = away from the triangle that owns the edge: test which side has walk surface
                var mid = (a + b) * 0.5f;
                if (walkGo.Raycast(new Ray(mid + n * 0.05f + Vector3.up, Vector3.down), out _, 2f)) n = -n;
                var pool = root.GetComponentsInChildren<Renderer>(true).First(x => x.name == "ENV_06_rainwater_skin").bounds;
                pool.Expand(new Vector3(0.6f, 10f, 0.6f));
                bool rim = pool.Contains(mid);
                float runStart = -1, runEnd = -1;
                void Flush()
                {
                    if (closeInto == null || runStart < 0 || rim) { runStart = -1; return; }
                    var p0 = a + along / len * runStart; var p1 = a + along / len * runEnd;
                    var box = new GameObject("Closure").AddComponent<BoxCollider>();
                    box.gameObject.layer = InvisibleLayer;
                    box.transform.SetParent(closeInto, true);
                    box.transform.position = (p0 + p1) * 0.5f + Vector3.up * 0.75f + n * 0.06f;
                    box.transform.rotation = Quaternion.LookRotation(along / len, Vector3.up);
                    box.size = new Vector3(0.1f, 1.5f, (p1 - p0).magnitude + 0.3f);
                    runStart = -1;
                }
                for (float d = 0.125f; d < len; d += 0.25f)
                {
                    samples++;
                    var p = a + along / len * d;
                    bool wall = Physics.Raycast(p + Vector3.up * 0.4f, n, 0.8f) || Physics.Raycast(p + Vector3.up * 1.1f, n, 0.8f);
                    if (wall) { walled++; Flush(); continue; }
                    bool support = Physics.Raycast(p + n * 0.35f + Vector3.up * 0.3f, Vector3.down, out var hit, 1.5f) && hit.point.y > p.y - 1.2f;
                    if (support) { stepped++; Flush(); continue; }
                    open.Add(p + n * 0.1f);
                    if (rim) rimOpen++;
                    if (runStart < 0) runStart = Mathf.Max(0, d - 0.125f);
                    runEnd = Mathf.Min(len, d + 0.125f);
                }
                Flush();
            }
            sb.AppendLine($"samples {samples}, walled {walled}, stepped/supported {stepped}, open {open.Count} (of which pool rim, left open by design: {rimOpen})");
            // cluster open samples
            var clusters = new List<List<Vector3>>();
            foreach (var p in open)
            {
                var c = clusters.FirstOrDefault(cl => cl.Any(q => (q - p).sqrMagnitude < 0.6f * 0.6f));
                if (c == null) clusters.Add(new List<Vector3> { p }); else c.Add(p);
            }
            foreach (var c in clusters.OrderByDescending(c => c.Count))
            {
                var b = new Bounds(c[0], Vector3.zero); foreach (var p in c) b.Encapsulate(p);
                sb.AppendLine(string.Format(CultureInfo.InvariantCulture, "  OPEN span {0} samples, centre ({1:F2},{2:F2},{3:F2}), size ({4:F2},{5:F2})", c.Count, b.center.x, b.center.y, b.center.z, b.size.x, b.size.z));
            }
            // what stops a player who walks into each basin
            foreach (var name in new[] { "ENV_06_rainwater_skin", "ENV_06_spa_water" })
            {
                var r = root.GetComponentsInChildren<Renderer>(true).First(x => x.name == name);
                var c = r.bounds.center;
                bool hit = Physics.Raycast(c + Vector3.up * 2f, Vector3.down, out var h, 30f);
                sb.AppendLine(string.Format(CultureInfo.InvariantCulture, "  {0}: water at y={1:F3}; first collider below = {2}", name, c.y, hit ? $"{h.collider.name} at y={h.point.y:F3}" : "NONE (player would fall through)"));
            }
            return sb.ToString();
        }

        // ---------- Validation against Exchange.json totals ----------
        static string Validate(GameObject terrace, GameObject glints, GameObject cols, GameObject seed, GameObject scols)
        {
            var sb = new StringBuilder();
            void Section(string label, GameObject go, int expectMeshes, int expectPlaced, int expectUnique, int expectMats)
            {
                var filters = go.GetComponentsInChildren<MeshFilter>(true);
                int placed = 0, missingUv = 0, missingCol = 0, missingNormal = 0, missingTangent = 0, degenerate = 0, multiSub = 0;
                var unique = new HashSet<Mesh>();
                var mats = new HashSet<string>();
                var lines = new StringBuilder();
                foreach (var mf in filters)
                {
                    var m = mf.sharedMesh; if (m == null) continue;
                    int tris = 0; for (int s = 0; s < m.subMeshCount; s++) tris += (int)m.GetIndexCount(s) / 3;
                    placed += tris; unique.Add(m);
                    if (m.subMeshCount > 1) multiSub++;
                    if (m.uv == null || m.uv.Length == 0) missingUv++;
                    if (m.colors32 == null || m.colors32.Length == 0) missingCol++;
                    if (m.normals == null || m.normals.Length == 0) missingNormal++;
                    if (m.tangents == null || m.tangents.Length == 0) missingTangent++;
                    var v = m.vertices; var idx = m.triangles;
                    for (int i = 0; i < idx.Length; i += 3)
                        if (Vector3.Cross(v[idx[i + 1]] - v[idx[i]], v[idx[i + 2]] - v[idx[i]]).sqrMagnitude < 1e-14f) degenerate++;
                    var r = mf.GetComponent<Renderer>();
                    if (r) foreach (var mat in r.sharedMaterials) mats.Add(mat ? mat.name.Replace("_Day", "").Replace("_Night", "") : "<empty>");
                    var t = mf.transform;
                    lines.AppendLine(string.Format(CultureInfo.InvariantCulture, "    {0}: tris {1} sub {2} mesh {3} pos ({4:F3},{5:F3},{6:F3}) rot ({7:F1},{8:F1},{9:F1}) scale ({10:F3},{11:F3},{12:F3}) boundsSize ({13:F3},{14:F3},{15:F3})",
                        mf.name, tris, m.subMeshCount, m.name, t.position.x, t.position.y, t.position.z, t.eulerAngles.x, t.eulerAngles.y, t.eulerAngles.z,
                        t.lossyScale.x, t.lossyScale.y, t.lossyScale.z, (r ? r.bounds.size : m.bounds.size).x, (r ? r.bounds.size : m.bounds.size).y, (r ? r.bounds.size : m.bounds.size).z));
                }
                int uniqueTris = unique.Sum(m => { int c = 0; for (int s = 0; s < m.subMeshCount; s++) c += (int)m.GetIndexCount(s) / 3; return c; });
                sb.AppendLine($"{label}: meshes {filters.Length} (expected {expectMeshes}), placed tris {placed} (expected {expectPlaced}), unique meshes {unique.Count}, unique tris {uniqueTris} (expected {expectUnique}), materials {mats.Count} (expected {expectMats}: {string.Join(", ", mats.OrderBy(x => x))})");
                sb.AppendLine($"  missing UV0 {missingUv}, missing colours {missingCol}, missing normals {missingNormal}, missing tangents {missingTangent}, degenerate tris {degenerate}, multi-submesh meshes {multiSub}");
                sb.Append(lines);
            }
            Section("Terrace", terrace, 51, 26562, 23479, 7);
            Section("Optional_Glints", glints, 2, 120, 120, 1);
            Section("Collisions", cols, 11, 1132, 1132, 0);
            Section("Seedwing", seed, 81, 79434, 72416, 6);
            Section("Seedwing_Collisions", scols, 6, 892, 892, 0);
            return sb.ToString();
        }
    }
}
