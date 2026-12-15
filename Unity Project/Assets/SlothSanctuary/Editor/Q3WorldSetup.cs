// Joins the existing Seedwing section (lounge, bridge A and its bioluminescent forest) to the rill terrace
// test scene, fixes the pool rim and the dark pool floor at night, and checks the walkable route.
// The FBX exports are used as delivered; every change is a derived mesh under Q3_Terrace/Derived or
// Seedwing/Derived so the originals stay untouched and the change can be reverted by rebuilding without it.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;

namespace SlothSanctuary.EditorTools
{
    public static partial class Q3TerraceSetup
    {
        const string SeedwingFbx = Q3TerraceImport.SeedwingRoot + "Seedwing.fbx";
        const string SeedwingCollisionsFbx = Q3TerraceImport.SeedwingRoot + "Seedwing_Collisions.fbx";
        const string TerraceDerived = Root + "Derived/";
        const string SeedwingDerived = Q3TerraceImport.SeedwingRoot + "Derived/";

        // Seedwing is authored in the lounge frame. Blender (-17, -11, 3.05) restores the cluster frame the
        // terrace uses (Quest_Test.md step 3); Blender (x, y, z) is Unity (-x, z, -y).
        static readonly Vector3 SeedwingOffset = new Vector3(17f, 3.05f, 11f);
        static Vector3 FromSeedwing(float x, float y, float z) => SeedwingOffset + new Vector3(-x, z, -y);
        static Vector3 BridgeStart => FromSeedwing(4f, 5f, 0f);       // bridge A leaves the lounge deck
        static Vector3 BridgeEnd => FromSeedwing(11f, 16f, 0.45f);    // and lands on the terrace deck

        static readonly string[] WalkNames = { "COL_06_walk", "COL_06_bath_tread", "COL_06_bath_tread.001", "COL_06_bath_tread.002", "COL_A_Walk", "COL_Seedwing_Walk" };
        static readonly string[] PoolNames = { "ENV_06_Rill_Lining", "ENV_06_carved_pool_bowl", "ENV_06_Spa_Lining" };

        static string Fm(Vector3 v) => string.Format(CultureInfo.InvariantCulture, "({0:F2},{1:F2},{2:F2})", v.x, v.y, v.z);

        static Mesh SaveDerived(Mesh mesh, string dir, string name)
        {
            Directory.CreateDirectory(dir);
            string path = dir + name + ".asset";
            AssetDatabase.DeleteAsset(path);
            mesh.name = name;
            AssetDatabase.CreateAsset(mesh, path);
            return AssetDatabase.LoadAssetAtPath<Mesh>(path);
        }

        static MeshCollider TempCollider(GameObject go)
        {
            var c = go.AddComponent<MeshCollider>(); c.sharedMesh = go.GetComponent<MeshFilter>().sharedMesh; return c;
        }

        // ---------- Seedwing section ----------
        static string JoinSeedwing(GameObject root, GameObject terrace, GameObject cols, GameObject seed, GameObject scols)
        {
            var sb = new StringBuilder("Seedwing section:\n");
            PrefabUtility.UnpackPrefabInstance(seed, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            PrefabUtility.UnpackPrefabInstance(scols, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            var lodge = seed.transform.Cast<Transform>().First(t => t.name == "ARC_07_Lodge").position;
            var datum = seed.transform.Cast<Transform>().First(t => t.name == "INT_Datum_Up").position;
            sb.AppendLine($"  placed at {Fm(SeedwingOffset)}; lodge origin {Fm(lodge)}, INT_Datum_Up {(datum - lodge).magnitude:F3} m straight up");

            foreach (var t in seed.GetComponentsInChildren<Transform>(true))
            {
                bool moving = t.name.StartsWith("INT_Seedwing_Swing") || (t.parent && t.parent.name.StartsWith("INT_Seedwing_Swing"));
                GameObjectUtility.SetStaticEditorFlags(t.gameObject, moving ? 0 : StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccluderStatic | StaticEditorFlags.OccludeeStatic);
            }

            // Forest cells: one LODGroup per VEG_Grove_NN set (Quest_Test.md, Forest and moving seats).
            int groups = 0, single = 0;
            var cells = seed.GetComponentsInChildren<Renderer>(true).Where(r => r.name.StartsWith("VEG_Grove_"))
                .GroupBy(r => r.name.Substring(0, "VEG_Grove_NN".Length)).OrderBy(g => g.Key);
            foreach (var cell in cells)
            {
                var levels = cell.OrderBy(r => r.name).ToArray();
                if (levels.Length == 1) { single++; continue; }
                var b = levels[0].bounds;
                var holder = new GameObject("LOD_" + cell.Key);
                holder.transform.SetParent(seed.transform, false); holder.transform.position = b.center;
                GameObjectUtility.SetStaticEditorFlags(holder, StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccluderStatic | StaticEditorFlags.OccludeeStatic);
                foreach (var r in levels) r.transform.SetParent(holder.transform, true);
                var lodGroup = holder.AddComponent<LODGroup>();
                float[] heights = levels.Length == 3 ? new[] { 0.45f, 0.16f, 0f } : new[] { 0.45f, 0f };
                lodGroup.SetLODs(levels.Select((r, i) => new LOD(heights[i], new[] { r })).ToArray());
                lodGroup.fadeMode = LODFadeMode.None;
                lodGroup.RecalculateBounds();
                groups++;
            }
            sb.AppendLine($"  forest: {groups} LOD groups (0.45 / 0.16 / held to the horizon, no crossfade), {single} single-level cells");

            // The temporary return landing overlaps the terrace deck the bridge now reaches: remove the part of
            // the landing, its guards and its support that sits on the terrace. The east closure stays.
            var walk = cols.GetComponentsInChildren<MeshCollider>(true).First(c => c.name == "COL_06_walk");
            Physics.SyncTransforms();
            bool OnTerrace(Vector3 a, Vector3 b, Vector3 c)
            {
                var m = (a + b + c) / 3f;
                foreach (var o in new[] { Vector3.zero, new Vector3(0.2f, 0, 0), new Vector3(-0.2f, 0, 0), new Vector3(0, 0, 0.2f), new Vector3(0, 0, -0.2f) })
                    if (walk.Raycast(new Ray(new Vector3(m.x + o.x, 20f, m.z + o.z), Vector3.down), out var h, 40f) && m.y > h.point.y - 0.3f && m.y < h.point.y + 2.2f) return true;
                return false;
            }
            foreach (var (holder, name, dir) in new[] { (seed, "ARC_Test_Return", SeedwingDerived), (scols, "COL_Test_Return", SeedwingDerived), (scols, "COL_Test_Barriers", SeedwingDerived) })
            {
                var go = holder.GetComponentsInChildren<MeshFilter>(true).First(f => f.name == name).gameObject;
                var src = go.GetComponent<MeshFilter>().sharedMesh; var tf = go.transform;
                var v = src.vertices; var idx = src.triangles; var keep = new List<int>();
                for (int i = 0; i < idx.Length; i += 3)
                    if (!OnTerrace(tf.TransformPoint(v[idx[i]]), tf.TransformPoint(v[idx[i + 1]]), tf.TransformPoint(v[idx[i + 2]])))
                        keep.AddRange(new[] { idx[i], idx[i + 1], idx[i + 2] });
                sb.AppendLine($"  {name}: {idx.Length / 3} tris, {(idx.Length - keep.Count) / 3} on the terrace deck removed, {keep.Count / 3} kept");
                if (keep.Count == 0) { UnityEngine.Object.DestroyImmediate(go); continue; }
                var m = UnityEngine.Object.Instantiate(src); m.SetTriangles(keep, 0); m.RecalculateBounds();
                m = SaveDerived(m, dir, name + "_Joined");
                go.GetComponent<MeshFilter>().sharedMesh = m;
                var mc = go.GetComponent<MeshCollider>(); if (mc) mc.sharedMesh = m;
            }

            // Both exports carry their own crop of the same land. Drop the Seedwing land triangles that lie on the
            // terrace land (within 5 cm) so the two never fight in depth.
            var tLand = terrace.GetComponentsInChildren<MeshFilter>(true).First(f => f.name == "ENV_Land_Cliff").gameObject;
            var sLand = seed.GetComponentsInChildren<MeshFilter>(true).First(f => f.name == "ENV_Land_Cliff").gameObject;
            var tc = TempCollider(tLand); Physics.SyncTransforms();
            {
                var src = sLand.GetComponent<MeshFilter>().sharedMesh; var tf = sLand.transform; var v = src.vertices; var idx = src.triangles; var keep = new List<int>();
                for (int i = 0; i < idx.Length; i += 3)
                {
                    var m = tf.TransformPoint((v[idx[i]] + v[idx[i + 1]] + v[idx[i + 2]]) / 3f);
                    bool dup = tc.Raycast(new Ray(m + Vector3.up * 0.5f, Vector3.down), out var h, 1f) && Mathf.Abs(h.point.y - m.y) < 0.05f;
                    if (!dup) keep.AddRange(new[] { idx[i], idx[i + 1], idx[i + 2] });
                }
                var mesh = UnityEngine.Object.Instantiate(src); mesh.SetTriangles(keep, 0); mesh.RecalculateBounds();
                sLand.GetComponent<MeshFilter>().sharedMesh = SaveDerived(mesh, SeedwingDerived, "ENV_Land_Cliff_Joined");
                sb.AppendLine($"  Seedwing ENV_Land_Cliff: {(idx.Length - keep.Count) / 3} of {idx.Length / 3} triangles coincide with the terrace land and were removed");
            }
            UnityEngine.Object.DestroyImmediate(tc);

            int rend = seed.GetComponentsInChildren<Renderer>(true).Length;
            int tris = seed.GetComponentsInChildren<MeshFilter>(true).Sum(f => f.sharedMesh.triangles.Length / 3);
            sb.AppendLine($"  Seedwing renderers {rend}, stored triangles {tris} (all LOD levels; only one level per cell draws)");
            return sb.ToString();
        }

        // ---------- Pool rim ----------
        // The terrace keeps the original lodge pool shell inside ARC_06_Lodge. Its walls and floor sit on the new
        // lining, so they poke through at the waterline as a ragged line and in patches on the floor. Triangles of
        // the shell that face into the pool and lie wholly below the lining's top are removed; those that cross it
        // are cut back to the lining's top. Nothing is added.
        static string FixPoolRim(GameObject terrace)
        {
            var lining = terrace.GetComponentsInChildren<MeshFilter>(true).First(f => f.name == "ENV_06_Rill_Lining");
            var skinGo = terrace.GetComponentsInChildren<MeshFilter>(true).First(f => f.name == "ENV_06_rainwater_skin").gameObject;
            var lodgeMf = terrace.GetComponentsInChildren<MeshFilter>(true).First(f => f.name == "ARC_06_Lodge");
            float top = lining.sharedMesh.vertices.Max(p => lining.transform.TransformPoint(p).y);
            var skin = TempCollider(skinGo); Physics.SyncTransforms();
            var centre = skinGo.GetComponent<Renderer>().bounds.center;
            bool InPool(Vector3 p)
            {
                var toC = new Vector3(centre.x - p.x, 0, centre.z - p.z); var d = toC.magnitude; if (d > 1e-3f) toC /= d;
                return skin.Raycast(new Ray(new Vector3(p.x, top + 1, p.z) + toC * 0.15f, Vector3.down), out _, 3f);
            }
            var src = lodgeMf.sharedMesh; var tf = lodgeMf.transform;
            var v = src.vertices; var n = src.normals; var idx = src.triangles;
            var keep = new List<int>(); var clamp = new HashSet<int>(); int removed = 0, cut = 0;
            for (int i = 0; i < idx.Length; i += 3)
            {
                int a = idx[i], b = idx[i + 1], c = idx[i + 2];
                Vector3 pa = tf.TransformPoint(v[a]), pb = tf.TransformPoint(v[b]), pc = tf.TransformPoint(v[c]);
                var m = (pa + pb + pc) / 3f;
                int below = (pa.y < top ? 1 : 0) + (pb.y < top ? 1 : 0) + (pc.y < top ? 1 : 0);
                if (below == 0 || m.y < 1.0f || !InPool(m)) { keep.AddRange(new[] { a, b, c }); continue; }
                var nrm = tf.TransformDirection(n[a] + n[b] + n[c]).normalized;
                var inward = new Vector3(centre.x - m.x, 0, centre.z - m.z).normalized;
                bool facesPool = nrm.y > 0.5f || Vector3.Dot(nrm, inward) > 0.2f;
                if (!facesPool) { keep.AddRange(new[] { a, b, c }); continue; }
                if (below == 3) { removed++; continue; }
                keep.AddRange(new[] { a, b, c }); cut++;
                foreach (var k in new[] { a, b, c }) if (tf.TransformPoint(v[k]).y < top) clamp.Add(k);
            }
            var nv = (Vector3[])v.Clone();
            foreach (var k in clamp) { var w = tf.TransformPoint(nv[k]); w.y = top; nv[k] = tf.InverseTransformPoint(w); }
            var mesh = UnityEngine.Object.Instantiate(src); mesh.vertices = nv; mesh.SetTriangles(keep, 0); mesh.RecalculateBounds();
            lodgeMf.sharedMesh = SaveDerived(mesh, TerraceDerived, "ARC_06_Lodge_RimFix");
            UnityEngine.Object.DestroyImmediate(skin);
            return $"Pool rim: lining top y={top:F3}; old lodge pool-shell triangles removed {removed}, cut back to the lining top {cut} ({clamp.Count} vertices moved); lodge {idx.Length / 3} -> {keep.Count / 3} triangles\n";
        }

        // ---------- Night pool floor ----------
        // The lining's baked lens falloff drops to about a third of the wall level in the middle of the pool.
        // The night copy lifts only the dim end of that falloff (walls unchanged), so the floor reads as
        // softly lit by the same lenses. Same mesh, same triangles, vertex colours only; Day keeps the original.
        static string MakeNightLining(GameObject terrace)
        {
            var mf = terrace.GetComponentsInChildren<MeshFilter>(true).First(f => f.name == "ENV_06_Rill_Lining");
            var src = mf.sharedMesh; var cols = src.colors;
            float L(Color c) => c.r * 0.3f + c.g * 0.59f + c.b * 0.11f;
            float lo = cols.Min(L), hi = cols.Max(L);
            var nc = new Color[cols.Length];
            for (int i = 0; i < cols.Length; i++)
            {
                float t = Mathf.Clamp01((L(cols[i]) - lo) / Mathf.Max(1e-4f, hi - lo));
                float f = 1f + 0.75f * (1f - t) * (1f - t);
                nc[i] = new Color(Mathf.Min(1, cols[i].r * f), Mathf.Min(1, cols[i].g * f), Mathf.Min(1, cols[i].b * f), cols[i].a);
            }
            var mesh = UnityEngine.Object.Instantiate(src); mesh.colors = nc;
            SaveDerived(mesh, TerraceDerived, "ENV_06_Rill_Lining_Night");
            return $"Night lining: falloff luminance {lo:F3}..{hi:F3}; floor lifted to {L(nc[Array.IndexOf(cols.Select(L).ToArray(), lo)]):F3}, walls unchanged\n";
        }

        // Pool-floor support: the lining with every triangle in both windings, so the floor and steps that
        // were exported facing down still hold a player from above. Collider only; never rendered.
        static Mesh DoubleSided(Mesh src)
        {
            var idx = src.triangles; var both = new int[idx.Length * 2];
            for (int i = 0; i < idx.Length; i += 3)
            { both[i] = idx[i]; both[i + 1] = idx[i + 1]; both[i + 2] = idx[i + 2]; both[idx.Length + i] = idx[i]; both[idx.Length + i + 1] = idx[i + 2]; both[idx.Length + i + 2] = idx[i + 1]; }
            var m = new Mesh { indexFormat = src.indexFormat }; m.vertices = src.vertices; m.triangles = both; m.RecalculateBounds();
            return SaveDerived(m, TerraceDerived, src.name + "_Collider");
        }

        static void ApplyLining(GameObject root, string lighting)
        {
            var mf = root.GetComponentsInChildren<MeshFilter>(true).First(f => f.name == "ENV_06_Rill_Lining");
            var original = AssetDatabase.LoadAllAssetsAtPath(TerraceFbx).OfType<Mesh>().First(m => m.name == "ENV_06_Rill_Lining");
            mf.sharedMesh = lighting == "Night" ? AssetDatabase.LoadAssetAtPath<Mesh>(TerraceDerived + "ENV_06_Rill_Lining_Night.asset") : original;
        }

        // ---------- Route check ----------
        // A 0.25 m grid over every walk surface. A cell is standable when the first surface below is a walk
        // collider and a 0.2 m radius, 1.6 m tall capsule fits on it. Cells join when the step is at most 0.35 m.
        // A fall edge is a standable cell next to open space with no support within 1.2 m below.
        public static string NavCheck(GameObject root, Transform spawn)
        {
            Physics.SyncTransforms();
            var walks = root.GetComponentsInChildren<Collider>(true).Where(c => WalkNames.Contains(c.name)).ToList();
            var area = walks[0].bounds; foreach (var w in walks) area.Encapsulate(w.bounds); area.Expand(new Vector3(1, 0, 1));
            const float step = 0.25f;
            int nx = Mathf.CeilToInt(area.size.x / step), nz = Mathf.CeilToInt(area.size.z / step);
            var hgt = new float[nx, nz]; var kind = new byte[nx, nz]; // 0 none, 1 walk, 2 pool, 3 other
            var free = new bool[nx, nz]; var what = new string[nx, nz];
            Vector3 P(int i, int k, float y) => new Vector3(area.min.x + (i + 0.5f) * step, y, area.min.z + (k + 0.5f) * step);
            bool Fits(Vector3 p) => !Physics.CheckCapsule(p + Vector3.up * 0.45f, p + Vector3.up * 1.4f, 0.2f, ~0, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < nx; i++)
                for (int k = 0; k < nz; k++)
                {
                    var o = P(i, k, area.max.y + 6f);
                    if (!Physics.Raycast(o, Vector3.down, out var h, 60f, ~0, QueryTriggerInteraction.Ignore)) { hgt[i, k] = float.NaN; continue; }
                    hgt[i, k] = h.point.y; what[i, k] = h.collider.name;
                    kind[i, k] = (byte)(WalkNames.Contains(h.collider.name) ? 1 : PoolNames.Contains(h.collider.name) ? 2 : 3);
                    free[i, k] = kind[i, k] == 1 && Fits(h.point);
                }
            (int, int) Cell(Vector3 p) => (Mathf.Clamp(Mathf.FloorToInt((p.x - area.min.x) / step), 0, nx - 1), Mathf.Clamp(Mathf.FloorToInt((p.z - area.min.z) / step), 0, nz - 1));
            var start = Cell(spawn.position);
            var seen = new bool[nx, nz]; var q = new Queue<(int, int)>();
            var sb = new StringBuilder("Route check (0.25 m grid, 0.2 m x 1.6 m capsule, steps up to 0.35 m):\n");
            sb.AppendLine($"  spawn {Fm(spawn.position)} on {what[start.Item1, start.Item2]}, capsule fits {free[start.Item1, start.Item2]}, facing {spawn.eulerAngles.y:F0} deg");
            if (free[start.Item1, start.Item2]) { seen[start.Item1, start.Item2] = true; q.Enqueue(start); }
            var dirs = new[] { (1, 0), (-1, 0), (0, 1), (0, -1) };
            var falls = new List<Vector3>(); int poolEdges = 0;
            var basins = root.GetComponentsInChildren<Renderer>(true).Where(r => PoolNames.Contains(r.name)).Select(r => r.bounds).ToList();
            bool InBasin(Vector3 p) => basins.Any(bb => p.x > bb.min.x - 0.15f && p.x < bb.max.x + 0.15f && p.z > bb.min.z - 0.15f && p.z < bb.max.z + 0.15f && p.y > bb.min.y && p.y < bb.max.y + 0.3f);
            while (q.Count > 0)
            {
                var (i, k) = q.Dequeue();
                foreach (var (di, dk) in dirs)
                {
                    int a = i + di, b = k + dk; if (a < 0 || b < 0 || a >= nx || b >= nz) continue;
                    if (free[a, b] && Mathf.Abs(hgt[a, b] - hgt[i, k]) <= 0.35f) { if (!seen[a, b]) { seen[a, b] = true; q.Enqueue((a, b)); } continue; }
                    if (kind[a, b] == 1) continue; // a walk cell that is blocked or a tall step is not a fall
                    var edge = P(a, b, hgt[i, k]);
                    if (!Fits(edge)) continue; // a wall, rail, closure or barrier stops the player
                    if (kind[a, b] == 2 || InBasin(edge)) { poolEdges++; continue; }
                    bool support = !float.IsNaN(hgt[a, b]) && hgt[a, b] > hgt[i, k] - 1.2f;
                    if (!support) falls.Add(edge);
                }
            }
            var reached = walks.ToDictionary(w => w.name, w => 0);
            for (int i = 0; i < nx; i++) for (int k = 0; k < nz; k++) if (seen[i, k] && reached.ContainsKey(what[i, k])) reached[what[i, k]]++;
            sb.AppendLine("  standable cells reached from the spawn, by surface: " + string.Join(", ", reached.Select(kv => $"{kv.Key} {kv.Value}")));
            var targets = new List<(string, Vector3)> { ("terrace end of bridge A", BridgeEnd), ("lounge end of bridge A", BridgeStart) };
            foreach (var t in root.GetComponentsInChildren<Transform>(true).Where(t => t.name.StartsWith("INT_Test_Spawn") || t.name.StartsWith("INT_Seedwing_BoardPoint") || t.name.StartsWith("INT_Seedwing_Exit")))
                targets.Add((t.name, t.position));
            foreach (var (name, p) in targets)
            {
                var (ci, ck) = Cell(p); bool ok = false;
                for (int a = ci - 2; a <= ci + 2 && !ok; a++) for (int b = ck - 2; b <= ck + 2 && !ok; b++) if (a >= 0 && b >= 0 && a < nx && b < nz && seen[a, b]) ok = true;
                sb.AppendLine($"  {name} {Fm(p)}: {(ok ? "reached" : "NOT reached")}");
            }
            sb.AppendLine($"  pool and spa edges a player can step into: {poolEdges} cell sides (by design; the pool floor is 1.5 m down and holds the player)");
            sb.AppendLine($"  fall edges anywhere else: {falls.Count} cell sides");
            var clusters = new List<List<Vector3>>();
            foreach (var p in falls) { var c = clusters.FirstOrDefault(cl => cl.Any(x => (x - p).sqrMagnitude < 0.5f)); if (c == null) clusters.Add(new List<Vector3> { p }); else c.Add(p); }
            foreach (var c in clusters.OrderByDescending(c => c.Count).Take(20))
            { var b = new Bounds(c[0], Vector3.zero); foreach (var p in c) b.Encapsulate(p); sb.AppendLine($"    fall span {c.Count} at {Fm(b.center)} size {b.size.x:F2} x {b.size.z:F2}"); }
            return sb.ToString();
        }

        public static void NavCheckCli()
        {
            try
            {
                var scene = UnityEditor.SceneManagement.EditorSceneManager.OpenScene(ScenePath, UnityEditor.SceneManagement.OpenSceneMode.Single);
                var root = scene.GetRootGameObjects().First(g => g.name == "Q3_Terrace_Test");
                File.WriteAllText(Path.Combine(EvidenceDir, "q3_route_check.txt"), NavCheck(root, root.transform.Find("Spawn_Deck")));
                EditorApplication.Exit(0);
            }
            catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
        }
    }
}
