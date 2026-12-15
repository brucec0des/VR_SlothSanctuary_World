// Read-only measurements used to plan the combined rill terrace and Seedwing test world.
// Batch entry point: SlothSanctuary.EditorTools.Q3WorldProbe.Run (writes BaselineEvidence/q3_world_probe.txt).
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace SlothSanctuary.EditorTools
{
    public static class Q3WorldProbe
    {
        static string F(Vector3 v) => string.Format(CultureInfo.InvariantCulture, "({0:F2},{1:F2},{2:F2})", v.x, v.y, v.z);

        public static void Run()
        {
            try
            {
                var text = Probe();
                File.WriteAllText(Path.Combine(Path.GetDirectoryName(Application.dataPath), "BaselineEvidence", "q3_world_probe.txt"), text);
                EditorApplication.Exit(0);
            }
            catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
        }


        // Close-up rim diagnosis in the built test scene: which meshes form the ragged line at the waterline.
        public static void RimRun()
        {
            try
            {
                var scene = EditorSceneManager.OpenScene(Q3TerraceSetup.ScenePath, OpenSceneMode.Single);
                var root = scene.GetRootGameObjects().First(g => g.name == "Q3_Terrace_Test");
                var sb = new StringBuilder();
                var skin = Find(root, "ENV_06_rainwater_skin").GetComponent<Renderer>().bounds;
                float water = skin.center.y;
                var liningGo = Find(root, "ENV_06_Rill_Lining");
                var lc = Col(liningGo);
                foreach (var name in new[] { "ARC_06_Lodge", "ENV_06_carved_pool_bowl", "ARC_06_Bezels" })
                {
                    var go = Find(root, name); var m = go.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var idx = m.triangles; var tf = go.transform;
                    int inBasin = 0, belowWater = 0, inFront = 0; float minY = 99;
                    for (int i = 0; i < idx.Length; i += 3)
                    {
                        var a = tf.TransformPoint(v[idx[i]]); var b = tf.TransformPoint(v[idx[i + 1]]); var c = tf.TransformPoint(v[idx[i + 2]]);
                        var cen = (a + b + c) / 3f;
                        var flat = new Vector3(cen.x, skin.center.y, cen.z);
                        var grown = skin; grown.Expand(new Vector3(0.3f, 4f, 0.3f));
                        if (!grown.Contains(cen) || cen.y > 3.52f || cen.y < 1.5f) continue;
                        inBasin++; float lo = Mathf.Min(a.y, Mathf.Min(b.y, c.y)); minY = Mathf.Min(minY, lo);
                        if (lo < water) belowWater++;
                        // is this triangle nearer the pool middle than the lining at the same height?
                        var toMid = new Vector3(skin.center.x - cen.x, 0, skin.center.z - cen.z).normalized;
                        if (!lc.Raycast(new Ray(cen + toMid * 0.02f, -toMid), out _, 0.6f) && lc.Raycast(new Ray(cen - toMid * 0.6f, toMid), out var h2, 0.58f)) inFront++;
                    }
                    sb.AppendLine($"{name}: tris in the basin footprint below the deck {inBasin}, reaching below the water {belowWater}, lowest y {minY:F3}, in front of the lining {inFront}");
                }
                File.WriteAllText(Path.Combine(Path.GetDirectoryName(Application.dataPath), "BaselineEvidence", "q3_rim_probe.txt"), sb.ToString());
                // close-up renders, with and without the lodge, to see which mesh makes the ragged edge
                var cam = new GameObject("TEMP_Rim").AddComponent<Camera>();
                cam.fieldOfView = 60; cam.nearClipPlane = 0.02f; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = Color.gray;
                var rt = new RenderTexture(1200, 800, 24) { antiAliasing = 4 }; cam.targetTexture = rt;
                var lodge = Find(root, "ARC_06_Lodge").GetComponent<Renderer>();
                var bowlR = Find(root, "ENV_06_carved_pool_bowl").GetComponent<Renderer>();
                var eyes = new[] { (new Vector3(skin.center.x, water + 0.9f, skin.min.z + 2.0f), new Vector3(skin.center.x, water, skin.max.z)), (new Vector3(skin.max.x - 1.5f, water + 0.6f, skin.center.z), new Vector3(skin.min.x, water - 0.1f, skin.center.z)) };
                int n = 0;
                foreach (var (eye, look) in eyes)
                {
                    n++;
                    foreach (var mode in new[] { "all", "nolodge", "nobowl" })
                    {
                        lodge.enabled = mode != "nolodge"; bowlR.enabled = mode != "nobowl";
                        cam.transform.position = eye; cam.transform.LookAt(look); cam.Render();
                        RenderTexture.active = rt; var tex = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
                        tex.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); tex.Apply();
                        File.WriteAllBytes(Path.Combine(Path.GetDirectoryName(Application.dataPath), "BaselineEvidence", "Screens", $"rim{n}_{mode}.png"), tex.EncodeToPNG());
                    }
                }
                lodge.enabled = true; bowlR.enabled = true;
                EditorApplication.Exit(0);
            }
            catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
        }


        public static void FloorRun()
        {
            try
            {
                EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                var terrace = Load("Assets/SlothSanctuary/Q3_Terrace/Water/Exchange/Q3_Terrace.fbx", Vector3.zero);
                var sb = new StringBuilder();
                foreach (var name in new[] { "ENV_06_Rill_Lining", "ENV_06_carved_pool_bowl", "ENV_06_Spa_Lining" })
                {
                    var go = Find(terrace, name); var m = go.GetComponent<MeshFilter>().sharedMesh; var tf = go.transform;
                    var v = m.vertices; var n = m.normals; var idx = m.triangles;
                    float minY = v.Min(p => tf.TransformPoint(p).y);
                    int up = 0, down = 0, side = 0, agree = 0, disagree = 0; float areaUp = 0, areaDown = 0;
                    for (int i = 0; i < idx.Length; i += 3)
                    {
                        Vector3 a = tf.TransformPoint(v[idx[i]]), b = tf.TransformPoint(v[idx[i + 1]]), c = tf.TransformPoint(v[idx[i + 2]]);
                        var w = Vector3.Cross(b - a, c - a); // Unity front face: clockwise, normal = cross(b-a, c-a)
                        var vn = tf.TransformDirection(n[idx[i]] + n[idx[i + 1]] + n[idx[i + 2]]);
                        if (Vector3.Dot(w, vn) > 0) agree++; else disagree++;
                        if ((a.y + b.y + c.y) / 3 > minY + 0.4f) continue;
                        float ny = w.normalized.y;
                        if (ny > 0.7f) { up++; areaUp += w.magnitude / 2; } else if (ny < -0.7f) { down++; areaDown += w.magnitude / 2; } else side++;
                    }
                    sb.AppendLine($"{name}: tris {idx.Length / 3}, winding agrees with normals {agree}, disagrees {disagree}; lowest 0.4 m: facing up {up} ({areaUp:F1} m2), facing down {down} ({areaDown:F1} m2), sides {side}");
                }
                File.WriteAllText(Path.Combine(Path.GetDirectoryName(Application.dataPath), "BaselineEvidence", "q3_floor_probe.txt"), sb.ToString());
                EditorApplication.Exit(0);
            }
            catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
        }

        static GameObject Load(string path, Vector3 pos)
        {
            var go = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(path));
            go.transform.position = pos; return go;
        }

        static MeshCollider Col(GameObject g) { var c = g.GetComponent<MeshCollider>(); if (!c) c = g.AddComponent<MeshCollider>(); c.sharedMesh = g.GetComponent<MeshFilter>().sharedMesh; return c; }

        static GameObject Find(GameObject root, string name) => root.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == name)?.gameObject;

        static string Probe()
        {
            AssetDatabase.Refresh();
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var sb = new StringBuilder();
            var terrace = Load("Assets/SlothSanctuary/Q3_Terrace/Water/Exchange/Q3_Terrace.fbx", Vector3.zero);
            var tcols = Load("Assets/SlothSanctuary/Q3_Terrace/Water/Exchange/Q3_Collisions.fbx", Vector3.zero);
            // Seedwing is authored in the lounge-local frame; Blender (-17,-11,3.05) restores the cluster frame.
            var offset = new Vector3(17f, 3.05f, 11f);
            var seed = Load("Assets/SlothSanctuary/Seedwing/Seedwing.fbx", offset);
            var scols = Load("Assets/SlothSanctuary/Seedwing/Seedwing_Collisions.fbx", offset);

            sb.AppendLine("Seedwing materials: " + string.Join(", ", AssetDatabase.LoadAllAssetsAtPath("Assets/SlothSanctuary/Seedwing/Seedwing.fbx").OfType<Material>().Select(m => m.name).Distinct()));
            var lodge = Find(seed, "ARC_07_Lodge").transform.position;
            foreach (var n in new[] { "INT_Datum_East", "INT_Datum_Up" })
                sb.AppendLine($"{n}: {F(Find(seed, n).transform.position)} distance from lodge origin {(Find(seed, n).transform.position - lodge).magnitude:F3} direction {F((Find(seed, n).transform.position - lodge).normalized)}");
            foreach (var n in new[] { "INT_Test_Spawn", "INT_Test_Look", "INT_Test_Return", "INT_Seedwing_Axle_A", "INT_Seedwing_Axle_B", "INT_Seedwing_Swing_A", "INT_Seedwing_Seat_A", "INT_Seedwing_BoardPoint_A", "INT_Seedwing_Exit_A", "INT_Facing_A" })
            { var g = Find(seed, n); if (g) sb.AppendLine($"{n}: pos {F(g.transform.position)} rot {F(g.transform.eulerAngles)}"); }

            void BoundsOf(GameObject root, string label)
            {
                foreach (var r in root.GetComponentsInChildren<Renderer>(true).OrderBy(r => r.name))
                {
                    if (r.name.StartsWith("VEG_Grove") || r.name.StartsWith("FUR_06")) continue;
                    var mf = r.GetComponent<MeshFilter>();
                    sb.AppendLine($"  {label} {r.name}: min {F(r.bounds.min)} max {F(r.bounds.max)} tris {(mf ? mf.sharedMesh.triangles.Length / 3 : 0)} mats {string.Join("/", r.sharedMaterials.Select(m => m ? m.name : "-"))}");
                }
            }
            sb.AppendLine("Bounds:"); BoundsOf(terrace, "T"); BoundsOf(tcols, "TC"); BoundsOf(seed, "S"); BoundsOf(scols, "SC");
            var groves = seed.GetComponentsInChildren<Renderer>(true).Where(r => r.name.StartsWith("VEG_Grove")).ToList();
            var gb = groves[0].bounds; foreach (var g in groves) gb.Encapsulate(g.bounds);
            sb.AppendLine($"  S VEG_Grove_* x{groves.Count}: min {F(gb.min)} max {F(gb.max)} tris {groves.Sum(g => g.GetComponent<MeshFilter>().sharedMesh.triangles.Length / 3)}");

            // Duplicate land: Seedwing land triangles lying on the terrace land surface.
            foreach (var pair in new[] { ("ENV_Land_Cliff", "ENV_Land_Cliff"), ("ENV_Arenal watershed", "ENV_Land_Cliff"), ("VEG_Secondary forest", "ENV_Land_Cliff") })
            {
                var sGo = Find(seed, pair.Item1); var tGo = Find(terrace, pair.Item2);
                if (!sGo || !tGo) continue;
                var tc = Col(tGo); tc.sharedMesh = tGo.GetComponent<MeshFilter>().sharedMesh;
                Physics.SyncTransforms();
                var m = sGo.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var idx = m.triangles; var tf = sGo.transform;
                int coincident = 0, covered = 0, total = idx.Length / 3;
                for (int i = 0; i < idx.Length; i += 3)
                {
                    var c = tf.TransformPoint((v[idx[i]] + v[idx[i + 1]] + v[idx[i + 2]]) / 3f);
                    if (tc.Raycast(new Ray(c + Vector3.up * 200, Vector3.down), out var h, 400))
                    {
                        covered++;
                        if (Mathf.Abs(h.point.y - c.y) < 0.05f) coincident++;
                    }
                }
                sb.AppendLine($"Seedwing {pair.Item1} vs terrace {pair.Item2}: {total} tris, {covered} over terrace land, {coincident} coincident within 5 cm");
            }

            // Bridge A junction: Seedwing walk ends vs terrace deck.
            foreach (var mc in scols.GetComponentsInChildren<MeshFilter>(true).Concat(tcols.GetComponentsInChildren<MeshFilter>(true)))
            { var c = mc.gameObject.AddComponent<MeshCollider>(); c.sharedMesh = mc.sharedMesh; }
            Physics.SyncTransforms();
            var bridgeEnd = offset + new Vector3(-11f, 0.45f, -16f); // Blender local (11,16,0.45)
            var bridgeStart = offset + new Vector3(-4f, 0f, -5f);    // Blender local (4,5,0)
            var returnPt = offset + new Vector3(-11f, 0.45f, -17.69f);
            foreach (var (label, p) in new[] { ("bridge start", bridgeStart), ("bridge end", bridgeEnd), ("return target", returnPt) })
            {
                var hits = Physics.RaycastAll(p + Vector3.up * 3, Vector3.down, 8).OrderBy(h => h.distance).Select(h => $"{h.collider.name}@{h.point.y:F3}");
                sb.AppendLine($"{label} {F(p)}: {string.Join(", ", hits)}");
            }
            // walk from the bridge end towards the terrace centre and report support
            var tWalk = Find(tcols, "COL_06_walk").GetComponent<MeshCollider>();
            var dir = (tWalk.bounds.center - bridgeEnd); dir.y = 0; dir.Normalize();
            for (float d = -2f; d <= 4f; d += 0.5f)
            {
                var p = bridgeEnd + dir * d;
                var hits = Physics.RaycastAll(p + Vector3.up * 3, Vector3.down, 8).OrderBy(h => h.distance).Select(h => $"{h.collider.name}@{h.point.y:F3}");
                sb.AppendLine($"  along {d:F1} m {F(p)}: {string.Join(", ", hits)}");
            }

            // Pool rim: boundary of the Rill lining vs the water and coping.
            var lining = Find(terrace, "ENV_06_Rill_Lining"); var skin = Find(terrace, "ENV_06_rainwater_skin");
            var bowl = Find(terrace, "ENV_06_carved_pool_bowl");
            float water = skin.GetComponent<Renderer>().bounds.center.y;
            sb.AppendLine($"Pool water y {water:F3}, skin bounds {F(skin.GetComponent<Renderer>().bounds.min)}..{F(skin.GetComponent<Renderer>().bounds.max)}");
            foreach (var go in new[] { lining, bowl, Find(terrace, "ENV_06_negative_edge"), Find(terrace, "ARC_06_Bezels"), Find(terrace, "FX_06_Recessed_lenses") })
            {
                var m = go.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var idx = m.triangles; var tf = go.transform;
                var weld = new Dictionary<Vector3Int, int>(); var map = new int[v.Length];
                for (int i = 0; i < v.Length; i++) { var k = Vector3Int.RoundToInt(v[i] * 1000); if (!weld.TryGetValue(k, out map[i])) { weld[k] = i; map[i] = i; } }
                var edges = new Dictionary<(int, int), int>();
                for (int t = 0; t < idx.Length; t += 3) for (int e = 0; e < 3; e++) { int a = map[idx[t + e]], b = map[idx[t + (e + 1) % 3]]; var k = a < b ? (a, b) : (b, a); edges[k] = edges.TryGetValue(k, out var c) ? c + 1 : 1; }
                var bverts = edges.Where(kv => kv.Value == 1).SelectMany(kv => new[] { kv.Key.Item1, kv.Key.Item2 }).Distinct().Select(i => tf.TransformPoint(v[i])).ToList();
                var ys = bverts.Select(p => p.y).OrderBy(y => y).ToList();
                var wy = v.Select(p => tf.TransformPoint(p).y).ToList();
                sb.AppendLine($"{go.name}: verts {v.Length} tris {idx.Length / 3} y {wy.Min():F3}..{wy.Max():F3}; boundary verts {bverts.Count}" + (ys.Count > 0 ? $" y {ys.First():F3}..{ys.Last():F3}, above water {ys.Count(y => y > water + 0.005f)}, within 3 cm of water {ys.Count(y => Mathf.Abs(y - water) < 0.03f)}" : ""));
                if (go == lining && ys.Count > 0)
                {
                    var hist = ys.GroupBy(y => Mathf.Round((y - water) * 20) / 20).OrderBy(g => g.Key).Select(g => $"{g.Key:+0.00;-0.00}:{g.Count()}");
                    sb.AppendLine("  lining boundary height above water (5 cm bins): " + string.Join(" ", hist));
                    // vertex colour against distance from the pool centre (night interior light falloff)
                    var cols = m.colors; var centre = skin.GetComponent<Renderer>().bounds.center;
                    if (cols != null && cols.Length == v.Length)
                    {
                        var bins = new SortedDictionary<int, List<float>>();
                        for (int i = 0; i < v.Length; i++)
                        {
                            var p = tf.TransformPoint(v[i]); var d = new Vector2(p.x - centre.x, p.z - centre.z).magnitude;
                            int b = Mathf.FloorToInt(d); if (!bins.ContainsKey(b)) bins[b] = new List<float>();
                            bins[b].Add(cols[i].r * 0.3f + cols[i].g * 0.59f + cols[i].b * 0.11f);
                        }
                        sb.AppendLine("  lining vertex colour luminance by distance from pool centre (m: mean/min/max, n): " + string.Join("  ", bins.Select(kv => $"{kv.Key}:{kv.Value.Average():F3}/{kv.Value.Min():F3}/{kv.Value.Max():F3} n{kv.Value.Count}")));
                        var floorY = v.Select(p => tf.TransformPoint(p).y).Min();
                        var floor = Enumerable.Range(0, v.Length).Where(i => tf.TransformPoint(v[i]).y < floorY + 0.15f).Select(i => cols[i].r * 0.3f + cols[i].g * 0.59f + cols[i].b * 0.11f).ToList();
                        sb.AppendLine($"  lining floor verts (within 15 cm of the lowest) {floor.Count}, luminance mean {floor.DefaultIfEmpty().Average():F3} min {floor.DefaultIfEmpty().Min():F3} max {floor.DefaultIfEmpty().Max():F3}");
                    }
                }
            }
            // Coverage of the pool floor seen from above: which mesh the eye sees through the water.
            var vis = new Dictionary<string, int>();
            var tr = terrace.GetComponentsInChildren<MeshFilter>(true).Where(f => f.gameObject != skin && f.name != "ENV_06_spa_water").ToList();
            foreach (var f in tr) { Col(f.gameObject); }
            Physics.SyncTransforms();
            var sbnd = skin.GetComponent<Renderer>().bounds;
            for (float x = sbnd.min.x; x <= sbnd.max.x; x += 0.25f)
                for (float z = sbnd.min.z; z <= sbnd.max.z; z += 0.25f)
                {
                    var o = new Vector3(x, water - 0.02f, z);
                    var sc = Col(skin);
                    if (!sc.Raycast(new Ray(o + Vector3.up, Vector3.down), out _, 2)) continue;
                    var hit = Physics.RaycastAll(o, Vector3.down, 6).Where(h => h.collider.transform.IsChildOf(terrace.transform) && h.collider.gameObject != skin).OrderBy(h => h.distance).FirstOrDefault();
                    string k = hit.collider ? hit.collider.name : "none"; vis[k] = vis.TryGetValue(k, out var n) ? n + 1 : 1;
                }
            sb.AppendLine("Seen straight down through the pool skin (0.25 m grid): " + string.Join(", ", vis.OrderByDescending(kv => kv.Value).Select(kv => $"{kv.Key} {kv.Value}")));
            return sb.ToString();
        }
    }
}
