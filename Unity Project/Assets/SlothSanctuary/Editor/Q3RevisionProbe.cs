// Read-only measurements for the post-headset revision: the spa's walls, the bar, the swing and hammock
// geometry, and close-up renders. Nothing in the scene or the assets is changed or saved.
// Batch entry point: SlothSanctuary.EditorTools.Q3RevisionProbe.Run (writes BaselineEvidence/q3_revision_probe.txt
// and BaselineEvidence/Screens/Probe_*.png). With -slothBlendDump <json>, compares the bar with the Blender source.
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
    public static class Q3RevisionProbe
    {
        static string F(Vector3 v) => string.Format(CultureInfo.InvariantCulture, "({0:F3},{1:F3},{2:F3})", v.x, v.y, v.z);
        static string Evidence => Path.Combine(Path.GetDirectoryName(Application.dataPath), "BaselineEvidence");
        public static readonly Bounds BarBox = new Bounds(new Vector3(7.76f, 4.20f, -12.355f), new Vector3(4.08f, 2.60f, 4.47f));

        public static void Run()
        {
            try
            {
                var sb = new StringBuilder();
                var scene = EditorSceneManager.OpenScene(Q3TerraceSetup.ScenePath, OpenSceneMode.Single);
                var root = scene.GetRootGameObjects().First(g => g.name == "Q3_Terrace_Test");
                Spa(root, sb);
                Bar(root, sb);
                Furniture(root, sb);
                Renders(root);
                File.WriteAllText(Path.Combine(Evidence, "q3_revision_probe.txt"), sb.ToString());
                EditorApplication.Exit(0);
            }
            catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
        }

        static GameObject Find(GameObject root, string n) => root.GetComponentsInChildren<Transform>(true).First(t => t.name == n).gameObject;

        static MeshCollider Col(GameObject go)
        {
            var c = go.GetComponent<MeshCollider>();
            if (c == null) { c = go.AddComponent<MeshCollider>(); c.sharedMesh = go.GetComponent<MeshFilter>().sharedMesh; }
            return c;
        }

        static IEnumerable<(Vector3 a, Vector3 b, Vector3 c)> Tris(GameObject go, Mesh m = null)
        {
            m = m ?? go.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var t = m.triangles; var tf = go.transform;
            for (int i = 0; i < t.Length; i += 3) yield return (tf.TransformPoint(v[t[i]]), tf.TransformPoint(v[t[i + 1]]), tf.TransformPoint(v[t[i + 2]]));
        }

        // The spa: which way each wall of the collision rim faces, and what a player standing in the water touches.
        static void Spa(GameObject root, StringBuilder sb)
        {
            var c = Find(root, "ENV_06_spa_water").GetComponent<Renderer>().bounds.center;
            sb.AppendLine($"Spa water centre {F(c)}");
            foreach (var n in new[] { "COL_06_spa_breast", "ENV_06_Spa_Lining", "ARC_06_geothermal_spa" })
            {
                var go = Find(root, n);
                var mesh = go.GetComponent<MeshCollider>() && n.StartsWith("COL") ? go.GetComponent<MeshCollider>().sharedMesh : go.GetComponent<MeshFilter>().sharedMesh;
                int top = 0, inward = 0, outward = 0, down = 0; var rIn = new List<float>(); var rOut = new List<float>();
                foreach (var (a, b, d) in Tris(go, mesh))
                {
                    var nrm = Vector3.Cross(b - a, d - a); if (nrm.sqrMagnitude < 1e-12f) continue; nrm.Normalize();
                    var cen = (a + b + d) / 3f; var radial = new Vector3(cen.x - c.x, 0, cen.z - c.z); float r = radial.magnitude; radial /= Mathf.Max(r, 1e-4f);
                    if (nrm.y > 0.6f) top++;
                    else if (nrm.y < -0.6f) down++;
                    else if (Vector3.Dot(nrm, radial) < 0) { inward++; rIn.Add(r); }
                    else { outward++; rOut.Add(r); }
                }
                var b0 = go.GetComponent<Renderer>() ? go.GetComponent<Renderer>().bounds : new Bounds();
                sb.AppendLine($"  {n}: up-facing {top}, down-facing {down}, walls facing the spa centre {inward} (radius {(rIn.Any() ? rIn.Min().ToString("F2") + "-" + rIn.Max().ToString("F2") : "-")}), walls facing away {outward} (radius {(rOut.Any() ? rOut.Min().ToString("F2") + "-" + rOut.Max().ToString("F2") : "-")})");
            }
            // Rays from inside the water outwards, at knee and hip height, against the collision rim only.
            var rim = Find(root, "COL_06_spa_breast").GetComponent<MeshCollider>();
            var lining = Col(Find(root, "ENV_06_Spa_Lining"));
            Physics.SyncTransforms();
            foreach (float y in new[] { 3.75f, 4.05f })
            {
                int front = 0, back = 0, none = 0; var dl = new List<float>(); var dr = new List<float>();
                for (int k = 0; k < 36; k++)
                {
                    var dir = Quaternion.Euler(0, k * 10, 0) * Vector3.forward; var o = new Vector3(c.x, y, c.z);
                    Physics.queriesHitBackfaces = false; bool f = rim.Raycast(new Ray(o, dir), out var hf, 5f);
                    Physics.queriesHitBackfaces = true; bool bb = rim.Raycast(new Ray(o, dir), out var hb, 5f);
                    bool l = lining.Raycast(new Ray(o, dir), out var hl, 5f);
                    Physics.queriesHitBackfaces = false;
                    if (f) { front++; dr.Add(hf.distance); } else if (bb) { back++; dr.Add(hb.distance); } else none++;
                    if (l) dl.Add(hl.distance);
                }
                sb.AppendLine($"  from the spa centre at y={y:F2}, 36 directions: rim wall faces the bather {front}, rim wall seen from behind {back}, no rim wall {none}; rim distance {(dr.Any() ? dr.Min().ToString("F2") + "-" + dr.Max().ToString("F2") : "-")} m, visible lining distance {(dl.Any() ? dl.Min().ToString("F2") + "-" + dl.Max().ToString("F2") : "-")} m");
            }
            Physics.queriesHitBackfaces = true;
            var floor = Physics.RaycastAll(new Vector3(c.x, 4.6f, c.z), Vector3.down, 3f).OrderBy(h => h.distance).Select(h => $"{h.collider.name} y={h.point.y:F3}");
            Physics.queriesHitBackfaces = false;
            sb.AppendLine("  straight down from above the spa centre: " + string.Join(", ", floor));
        }

        // The bar: what the imported lodge mesh has in the bar's footprint, and whether it matches the Blender source.
        static void Bar(GameObject root, StringBuilder sb)
        {
            var lodge = Find(root, "ARC_06_Lodge");
            var fbx = AssetDatabase.LoadAllAssetsAtPath(Q3TerraceSetup.TerraceFbx).OfType<Mesh>().First(m => m.name == "ARC_06_Lodge");
            var tris = Tris(lodge, fbx).Where(t => BarBox.Contains((t.a + t.b + t.c) / 3f)).ToList();
            sb.AppendLine($"Bar footprint {F(BarBox.min)}..{F(BarBox.max)}: imported ARC_06_Lodge triangles {tris.Count}");
            // open edges, and back-to-back or overlapping triangles
            var edges = new Dictionary<(long, long), int>();
            long K(Vector3 p) => (long)Mathf.Round(p.x * 1000) * 73856093 ^ (long)Mathf.Round(p.y * 1000) * 19349663 ^ (long)Mathf.Round(p.z * 1000) * 83492791;
            foreach (var t in tris) foreach (var (p, q) in new[] { (t.a, t.b), (t.b, t.c), (t.c, t.a) })
                { var e = K(p) < K(q) ? (K(p), K(q)) : (K(q), K(p)); edges[e] = edges.TryGetValue(e, out var n) ? n + 1 : 1; }
            sb.AppendLine($"  edges used by one triangle only (open edges) {edges.Count(e => e.Value == 1)}, by more than two {edges.Count(e => e.Value > 2)}");
            int up = 0, downF = 0; foreach (var t in tris) { var nn = Vector3.Cross(t.b - t.a, t.c - t.a).normalized; if (nn.y > 0.7f) up++; else if (nn.y < -0.7f) downF++; }
            sb.AppendLine($"  up-facing {up}, down-facing {downF}, others {tris.Count - up - downF}");
            string dump = null; var args = Environment.GetCommandLineArgs(); int ix = Array.IndexOf(args, "-slothBlendDump"); if (ix >= 0) dump = args[ix + 1];
            if (dump != null && File.Exists(dump))
            {
                var txt = File.ReadAllText(dump); int s = txt.IndexOf("\"bar_centroids_unity\""); int a0 = txt.IndexOf('[', s); int depth = 0, e0 = a0;
                for (int i = a0; i < txt.Length; i++) { if (txt[i] == '[') depth++; else if (txt[i] == ']') { depth--; if (depth == 0) { e0 = i; break; } } }
                var nums = txt.Substring(a0, e0 - a0 + 1).Replace("[", " ").Replace("]", " ").Split(new[] { ',', ' ' }, StringSplitOptions.RemoveEmptyEntries).Select(x => float.Parse(x, CultureInfo.InvariantCulture)).ToList();
                var src = new List<Vector3>(); for (int i = 0; i + 2 < nums.Count; i += 3) src.Add(new Vector3(nums[i], nums[i + 1], nums[i + 2]));
                var mine = tris.Select(t => (t.a + t.b + t.c) / 3f).ToList();
                int matched = 0; float worst = 0; var used = new bool[mine.Count];
                foreach (var p in src)
                {
                    int best = -1; float bd = 1e9f;
                    for (int i = 0; i < mine.Count; i++) { if (used[i]) continue; float d = (mine[i] - p).sqrMagnitude; if (d < bd) { bd = d; best = i; } }
                    if (best >= 0 && bd < 0.003f * 0.003f) { used[best] = true; matched++; worst = Mathf.Max(worst, Mathf.Sqrt(bd)); }
                }
                sb.AppendLine($"  Blender source triangles in the same footprint {src.Count}; matched one-to-one within 3 mm {matched}, unmatched in Blender {src.Count - matched}, unmatched in Unity {mine.Count - matched}, worst match {worst * 1000:F2} mm");
            }
        }

        // Swing and hammock: where a sitter's weight goes, and the solid shape of the seat.
        static void Furniture(GameObject root, StringBuilder sb)
        {
            foreach (var n in new[] { "INT_Seedwing_Swing_A", "INT_Seedwing_Swing_B", "FUR_Seedwing_Hammock_A", "FUR_Seedwing_Hammock_B" })
            {
                var go = Find(root, n); var r = go.GetComponent<Renderer>().bounds; var c = Col(go); Physics.SyncTransforms();
                sb.AppendLine($"{n}: pivot {F(go.transform.position)} bounds {F(r.min)}..{F(r.max)} rotation {F(go.transform.eulerAngles)}");
                var verts = go.GetComponent<MeshFilter>().sharedMesh.vertices.Select(v => go.transform.TransformPoint(v)).ToList();
                if (n.StartsWith("INT"))
                {
                    // the cocoon below the suspension: vertices more than 2.3 m below the pivot
                    var shell = verts.Where(v => v.y < go.transform.position.y - 2.3f).ToList();
                    var mn = shell.Aggregate(Vector3.positiveInfinity, Vector3.Min); var mx = shell.Aggregate(Vector3.negativeInfinity, Vector3.Max);
                    sb.AppendLine($"  cocoon (more than 2.3 m below the pivot): {shell.Count} vertices, {F(mn)}..{F(mx)}");
                    var seat = go.transform.position + new Vector3(0, 0.589f - 3.65f + 0.3f, -0.122f);
                    Physics.queriesHitBackfaces = true;
                    var hits = Physics.RaycastAll(seat, Vector3.down, 1f).Where(h => h.collider == c).OrderBy(h => h.distance).Select(h => $"y={h.point.y:F3} n={F(h.normal)}");
                    Physics.queriesHitBackfaces = false;
                    sb.AppendLine($"  straight down at the design seat point {F(seat - Vector3.up * 0.3f)}: " + string.Join(", ", hits));
                    // the cocoon's opening: horizontal rays from the seat point towards the board side (-Z) and back (+Z)
                    foreach (var d in new[] { Vector3.back, Vector3.forward, Vector3.left, Vector3.right })
                    {
                        Physics.queriesHitBackfaces = true; bool h = c.Raycast(new Ray(seat + Vector3.up * 0.15f, d), out var hh, 1.5f); Physics.queriesHitBackfaces = false;
                        sb.AppendLine($"    from 0.45 m above the seat point towards {F(d)}: {(h ? hh.distance.ToString("F2") + " m" : "open")}");
                    }
                }
                else
                {
                    // the sling's lowest line along its length
                    var line = new List<string>();
                    for (float t = -1.4f; t <= 1.41f; t += 0.2f)
                    {
                        var o = new Vector3(r.center.x, r.max.y + 0.5f, r.center.z + t);
                        Physics.queriesHitBackfaces = true; bool h = c.Raycast(new Ray(o, Vector3.down), out var hh, 3f); Physics.queriesHitBackfaces = false;
                        line.Add(h ? $"{t:F1}:{hh.point.y:F2}" : $"{t:F1}:-");
                    }
                    sb.AppendLine("  sling surface along its length (offset from centre in m: height): " + string.Join(" ", line));
                    var across = new List<string>();
                    for (float t = -0.5f; t <= 0.51f; t += 0.1f)
                    {
                        var o = new Vector3(r.center.x + t, r.max.y + 0.5f, r.center.z);
                        Physics.queriesHitBackfaces = true; bool h = c.Raycast(new Ray(o, Vector3.down), out var hh, 3f); Physics.queriesHitBackfaces = false;
                        across.Add(h ? $"{t:F1}:{hh.point.y:F2}" : $"{t:F1}:-");
                    }
                    sb.AppendLine("  across the middle: " + string.Join(" ", across));
                }
                UnityEngine.Object.DestroyImmediate(c);
            }
            foreach (var n in new[] { "INT_Seedwing_Board_A", "INT_Seedwing_Dismount_A", "INT_Seedwing_Sweep_A", "INT_Seedwing_Seat_A", "INT_Seedwing_Axle_A", "INT_Seedwing_Exit_A", "INT_Seedwing_BoardPoint_A" })
            {
                var t = root.GetComponentsInChildren<Transform>(true).FirstOrDefault(x => x.name == n);
                sb.AppendLine($"{n}: {(t ? F(t.position) + (t.GetComponent<Renderer>() ? " bounds " + F(t.GetComponent<Renderer>().bounds.size) : "") + " active " + t.gameObject.activeInHierarchy : "not in scene")}");
            }
            var walk = Find(root, "COL_Seedwing_Walk").GetComponent<MeshCollider>();
            foreach (var n in new[] { "FUR_Seedwing_Hammock_A", "FUR_Seedwing_Hammock_B" })
            {
                var r = Find(root, n).GetComponent<Renderer>().bounds; var s = new List<string>();
                foreach (var dx in new[] { -1.0f, -0.7f, 0.7f, 1.0f })
                {
                    var p = new Vector3(r.center.x + dx, 4.5f, r.center.z);
                    bool h = walk.Raycast(new Ray(p, Vector3.down), out var hh, 3f);
                    bool clear = h && !Physics.CheckCapsule(hh.point + Vector3.up * 0.45f, hh.point + Vector3.up * 1.4f, 0.2f, ~0, QueryTriggerInteraction.Ignore);
                    s.Add($"dx {dx:F1}: {(h ? "deck y=" + hh.point.y.ToString("F2") : "no deck")} {(clear ? "clear" : "blocked")}");
                }
                sb.AppendLine($"{n} side exits: " + string.Join("; ", s));
            }
        }

        static void Renders(GameObject root)
        {
            ShaderUtil.allowAsyncCompilation = false;
            var dir = Path.Combine(Evidence, "Screens"); Directory.CreateDirectory(dir);
            var camGo = new GameObject("TEMP_ProbeCamera"); var cam = camGo.AddComponent<Camera>();
            cam.fieldOfView = 70; cam.nearClipPlane = 0.03f; cam.farClipPlane = 200; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0.70f, 0.82f, 0.86f);
            var rt = new RenderTexture(1200, 900, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; cam.targetTexture = rt;
            var bar = BarBox.center; var spa = Find(root, "ENV_06_spa_water").GetComponent<Renderer>().bounds.center;
            var views = new (string, Vector3, Vector3)[]
            {
                ("Bar_Front", bar + new Vector3(-3.2f, 0.0f, 0.3f), bar + Vector3.down * 0.3f),
                ("Bar_Side", bar + new Vector3(-1.0f, 0.2f, 3.4f), bar + Vector3.down * 0.3f),
                ("Bar_Back", bar + new Vector3(2.6f, 0.4f, -1.0f), bar),
                ("Bar_Top", bar + new Vector3(-1.2f, 2.2f, 0.6f), bar + Vector3.down * 0.4f),
                ("Spa_Inside", spa + new Vector3(0.0f, 0.15f, 0.0f) + Vector3.right * 0.3f, spa + new Vector3(-2f, -0.2f, -0.5f)),
                ("Spa_Rim", spa + new Vector3(1.6f, 0.9f, 1.4f), spa + Vector3.down * 0.3f),
            };
            var lodge = Find(root, "ARC_06_Lodge").GetComponent<Renderer>();
            var shipped = lodge.sharedMaterials; var both = shipped.Select(m => { var x = new Material(m); x.SetFloat("_Cull", 0); return x; }).ToArray();
            cam.Render();
            foreach (var (name, eye, look) in views)
            {
                camGo.transform.position = eye; camGo.transform.LookAt(look);
                foreach (var mode in new[] { "Shipped", "BothSides" })
                {
                    lodge.sharedMaterials = mode == "Shipped" ? shipped : both;
                    cam.Render(); RenderTexture.active = rt;
                    var tex = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false); tex.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); tex.Apply();
                    File.WriteAllBytes(Path.Combine(dir, $"Probe_{name}_{mode}.png"), tex.EncodeToPNG()); UnityEngine.Object.DestroyImmediate(tex);
                }
            }
            lodge.sharedMaterials = shipped;
            RenderTexture.active = null; cam.targetTexture = null; UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(camGo);
        }
    }
}
