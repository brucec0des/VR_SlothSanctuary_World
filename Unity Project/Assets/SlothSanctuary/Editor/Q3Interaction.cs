// Post-headset revision of the test world: the spa's interior collision, seats on the two swings and the two
// hammocks, swinging, and the night amber and glow prototype. Everything uses stock Creator SDK components
// (BS Seat from the SDK's own Seat prefab, BS Synced Object, BS Billboard) and Unity physics that ships in a
// world bundle (Rigidbody, HingeJoint, BoxCollider, MeshCollider). No C# runs in the world.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using BS;
using UnityEditor;
using UnityEngine;

namespace SlothSanctuary.EditorTools
{
    public static partial class Q3TerraceSetup
    {
        const string SeatPrefabGuid = "fb1c6d01b9804fa9a77c30532a802802"; // GameObject > BS > Player > Seat
        const float LoungeDeck = 3.05f;
        // UserLayer9: the body and hands bump into it, but nobody stands on it, teleports onto it or past it.
        const int FurnitureLayer = 13;

        // ---------- Spa ----------
        // The spa's collision rim (COL_06_spa_breast) is only an outer wall facing away from the water, 1.93-2.26 m
        // from the centre, while the visible inner wall is 1.00-1.89 m out. A bather could walk through the visible
        // wall and meet the rim from behind. The lining itself becomes the inside collision, in both windings because
        // most of its floor and benches face down, exactly as the pool lining.
        static string SpaInterior(GameObject terrace)
        {
            var lining = Find(terrace, "ENV_06_Spa_Lining");
            var mc = lining.GetComponent<MeshCollider>(); if (mc == null) mc = lining.AddComponent<MeshCollider>();
            mc.sharedMesh = DoubleSided(lining.GetComponent<MeshFilter>().sharedMesh);
            Physics.SyncTransforms();
            var c = Find(terrace, "ENV_06_spa_water").GetComponent<Renderer>().bounds.center;
            var sb = new StringBuilder($"Spa interior: ENV_06_Spa_Lining is now the inside collision ({mc.sharedMesh.triangles.Length / 3} triangles, both windings)\n");
            bool floor = mc.Raycast(new Ray(new Vector3(c.x, 4.6f, c.z), Vector3.down), out var fh, 2f);
            sb.AppendLine($"  floor under the spa centre: {(floor ? "y=" + fh.point.y.ToString("F3", CultureInfo.InvariantCulture) : "none")}");
            // A 0.2 m capsule walking out from the centre stops at the visible wall in every direction.
            float worst = 0; int beyond = 0; var stops = new List<float>();
            var cols = new[] { mc, Find(terrace.transform.root.gameObject, "COL_06_spa_breast").GetComponent<Collider>() };
            for (int k = 0; k < 36; k++)
            {
                var dir = Quaternion.Euler(0, k * 10, 0) * Vector3.forward;
                var feet = new Vector3(c.x, (floor ? fh.point.y : 3.52f), c.z);
                // the wall the bather's body meets between knee and chest height
                float wall = 9;
                foreach (float y in new[] { 0.3f, 0.6f, 0.9f, 1.2f })
                    if (mc.Raycast(new Ray(feet + Vector3.up * y, dir), out var h, 3f)) wall = Mathf.Min(wall, h.distance);
                float stop = 9;
                foreach (float y in new[] { 0.3f, 0.6f, 0.9f, 1.2f })
                    foreach (var col in cols)
                        if (col.Raycast(new Ray(feet + Vector3.up * y, dir), out var h2, 3f)) stop = Mathf.Min(stop, h2.distance);
                stops.Add(stop);
                if (stop > wall + 0.01f) { beyond++; worst = Mathf.Max(worst, stop - wall); }
            }
            sb.AppendLine($"  36 directions from the centre: the first solid wall is {stops.Min():F2}-{stops.Max():F2} m out; directions where the body could pass the visible wall {beyond} (worst {worst:F2} m)");
            return sb.ToString();
        }

        // ---------- Seats ----------
        static GameObject NewSeat(string name, Transform parent, Vector3 position, float yaw, string id)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(AssetDatabase.GUIDToAssetPath(SeatPrefabGuid));
            if (prefab == null) throw new Exception("The Creator SDK Seat prefab is missing");
            var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, parent);
            PrefabUtility.UnpackPrefabInstance(go, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            go.name = name;
            go.transform.SetPositionAndRotation(position, Quaternion.Euler(0, yaw, 0));
            go.GetComponent<BSObjectId>().Id = id;
            return go;
        }

        struct PoseSpec { public Vector3 Pelvis, LFoot, RFoot, LKnee, RKnee, Chest; public Quaternion PelvisRot, FootRot; }

        static void ConfigureSeat(GameObject go, PoseSpec p, Vector3 worldExit, float reach, Vector3 clickCentre, Vector3 clickSize, bool legHologram, bool seatPoseOnly)
        {
            var seat = go.GetComponent<BSSeat>();
            var so = new SerializedObject(seat);
            so.FindProperty("viewMode").intValue = (int)SeatViewMode.UprightFollowYaw; // the horizon stays level while the seat swings
            so.FindProperty("unseatOnMove").boolValue = true;
            so.FindProperty("unseatOnJump").boolValue = true;
            so.FindProperty("useExitPosition").boolValue = true;
            so.FindProperty("exitPosition").vector3Value = go.transform.InverseTransformPoint(worldExit);
            so.FindProperty("showRuntimeVisual").boolValue = true;
            so.FindProperty("showLegHologram").boolValue = legHologram;
            if (seatPoseOnly) so.FindProperty("personalPoseMode").intValue = 2; // Use Seat Pose
            so.FindProperty("pose.pelvisPosition").vector3Value = p.Pelvis;
            so.FindProperty("pose.pelvisRotation").quaternionValue = p.PelvisRot;
            so.FindProperty("pose.leftFootPosition").vector3Value = p.LFoot;
            so.FindProperty("pose.rightFootPosition").vector3Value = p.RFoot;
            so.FindProperty("pose.leftFootRotation").quaternionValue = p.FootRot;
            so.FindProperty("pose.rightFootRotation").quaternionValue = p.FootRot;
            so.FindProperty("pose.leftKneeHint").vector3Value = p.LKnee;
            so.FindProperty("pose.rightKneeHint").vector3Value = p.RKnee;
            so.FindProperty("pose.chestHint").vector3Value = p.Chest;
            so.ApplyModifiedPropertiesWithoutUndo();
            var range = new SerializedObject(go.GetComponent<BSPointerRange>());
            range.FindProperty("distance").floatValue = reach;
            range.ApplyModifiedPropertiesWithoutUndo();
            var click = go.GetComponent<BoxCollider>(); click.isTrigger = true; click.center = clickCentre; click.size = clickSize;
            go.layer = 5; // UI: the only clickable layers are UI and Menu
            GameObjectUtility.SetStaticEditorFlags(go, 0);
        }

        static void SetSyncedObject(GameObject go, string id, bool collisionTakes)
        {
            var sync = go.GetComponent<BSSyncedObject>(); if (sync == null) sync = go.AddComponent<BSSyncedObject>();
            go.GetComponent<BSObjectId>().Id = id;
            var so = new SerializedObject(sync);
            so.FindProperty("syncPosition").boolValue = true;
            so.FindProperty("syncRotation").boolValue = true;
            so.FindProperty("takeOwnershipOnCollision").boolValue = collisionTakes; // touching a swing pushes it
            so.FindProperty("takeOwnershipOnProximity").boolValue = false;          // walking past never claims it
            so.FindProperty("takeOwnershipOnGrab").boolValue = false;
            so.FindProperty("kinematicIfNotOwned").boolValue = false;
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        static BoxCollider Box(Transform parent, string name, Vector3 worldCentre, Vector3 size)
        {
            var go = new GameObject(name); go.transform.SetParent(parent, false); go.transform.position = worldCentre;
            var b = go.AddComponent<BoxCollider>(); b.size = size; go.layer = FurnitureLayer; return b;
        }

        // A standing spot on the lounge deck near `target` where the player's capsule fits.
        static Vector3 ClearDeckSpot(Vector3 target, float radius = 1.2f)
        {
            Vector3 best = target; float bd = float.MaxValue;
            for (float dx = -radius; dx <= radius + 1e-3f; dx += 0.1f)
                for (float dz = -radius; dz <= radius + 1e-3f; dz += 0.1f)
                {
                    var o = new Vector3(target.x + dx, target.y + 2f, target.z + dz);
                    if (!Physics.Raycast(o, Vector3.down, out var h, 4f, ~0, QueryTriggerInteraction.Ignore) || !WalkNames.Contains(h.collider.name)) continue;
                    var p = h.point;
                    if (Physics.CheckCapsule(p + Vector3.up * 0.45f, p + Vector3.up * 1.4f, 0.25f, ~0, QueryTriggerInteraction.Ignore)) continue;
                    float d = new Vector2(dx, dz).sqrMagnitude; if (d < bd) { bd = d; best = p; }
                }
            if (bd == float.MaxValue) throw new Exception("No clear deck spot near " + Fm(target));
            return best;
        }

        // Swings: each cocoon turns about its axle on a hinge, ±15° as designed ("Rotate local X within ±15°.
        // Stop level before boarding."), with its seat inside. It is a synced physics object: the rider owns it,
        // and another player who touches it takes it while touching, so they can push it.
        static string BuildSwings(GameObject root, GameObject seed)
        {
            var sb = new StringBuilder("Swings:\n");
            foreach (var L in new[] { "A", "B" })
            {
                var swing = Find(seed, "INT_Seedwing_Swing_" + L);
                var seatMarker = Find(seed, "INT_Seedwing_Seat_" + L).transform.position;
                var exit = Find(seed, "INT_Seedwing_Exit_" + L).transform.position;
                var rig = new GameObject("RIG_Swing_" + L);
                rig.transform.SetParent(swing.transform.parent, false);
                rig.transform.SetPositionAndRotation(swing.transform.position, Quaternion.identity);
                swing.transform.SetParent(rig.transform, true);
                foreach (var t in rig.GetComponentsInChildren<Transform>(true)) GameObjectUtility.SetStaticEditorFlags(t.gameObject, 0);
                var cocoon = swing.GetComponent<Renderer>().bounds;
                // Solid shape: the seat base and cushion (Blender's COL_Test_Cushion proxy, extended to the cocoon's
                // underside) and the back shell. Ropes and the brass suspension stay without collision.
                var baseC = Box(rig.transform, "COL_Swing_Base", new Vector3(seatMarker.x, (cocoon.min.y + 3.633f) / 2, 12.60f), new Vector3(1.16f, 3.633f - cocoon.min.y, 0.80f));
                var back = Box(rig.transform, "COL_Swing_Back", new Vector3(seatMarker.x, 3.95f, 13.19f), new Vector3(1.40f, 0.90f, 0.48f));
                var rb = rig.AddComponent<Rigidbody>();
                rb.mass = 60; rb.linearDamping = 0.02f; rb.angularDamping = 0.05f; rb.interpolation = RigidbodyInterpolation.Interpolate;
                rb.useGravity = true; rb.isKinematic = false;
                rb.centerOfMass = new Vector3(0, -2.95f, 0); // straight below the axle, so the swing rests level
                var hinge = rig.AddComponent<HingeJoint>();
                hinge.axis = Vector3.right; hinge.anchor = Vector3.zero; hinge.autoConfigureConnectedAnchor = true;
                hinge.useLimits = true; hinge.limits = new JointLimits { min = -15, max = 15, bounciness = 0 };
                hinge.enableCollision = false;
                // Gravity brings it back to level; the hinge damper (damping ratio about 0.3 for a 60 kg cocoon hung
                // 3.07 m below its axle) lets a sway die away by itself instead of swinging for minutes.
                hinge.useSpring = true; hinge.spring = new JointSpring { spring = 0, damper = 600, targetPosition = 0 };
                SetSyncedObject(rig, "sloth-q3-swing-" + L.ToLowerInvariant(), true);
                // The seat: on the cushion at the design seat point, facing the board side (-Z).
                var seatGo = NewSeat("SEAT_Swing_" + L, rig.transform, new Vector3(seatMarker.x, 3.633f, seatMarker.z), 180, "sloth-q3-swing-" + L.ToLowerInvariant() + "-seat");
                float feetY = LoungeDeck - 3.633f;
                var pose = new PoseSpec
                {
                    Pelvis = new Vector3(0, 0.04f, 0), PelvisRot = Quaternion.identity,
                    LFoot = new Vector3(-0.14f, feetY, 0.475f), RFoot = new Vector3(0.14f, feetY, 0.475f), FootRot = Quaternion.identity,
                    LKnee = new Vector3(-0.14f, 0.15f, 0.45f), RKnee = new Vector3(0.14f, 0.15f, 0.45f), Chest = Vector3.zero,
                };
                // click area over the cushion (world z 12.20-13.00 is local -0.47..+0.33 here)
                ConfigureSeat(seatGo, pose, exit, 3.0f, new Vector3(0, 0.12f, -0.07f), new Vector3(1.0f, 0.35f, 0.80f), false, false);
                sb.AppendLine($"  {L}: hinge at {Fm(rig.transform.position)} about X, ±15°, mass 60 kg, hinge damper 600; colliders base {Fm(baseC.transform.position)} {Fm(baseC.size)} and back {Fm(back.transform.position)} {Fm(back.size)}; seat at {Fm(seatGo.transform.position)} facing -Z, exit {Fm(exit)}, reach 3.0 m");
            }
            return sb.ToString();
        }

        // Hammocks: a reclining seat in the sag of each sling, with a solid sling under the same kinematic body so
        // the person lying in it does not collide with it while others cannot walk through it.
        static string BuildHammocks(GameObject root, GameObject seed, GameObject scols)
        {
            var sb = new StringBuilder("Hammocks:\n");
            // The test furnishing proxy has one box over both hammocks, up to 4.36 m. Remove that box only.
            var furn = Find(scols, "COL_Test_Furnishings"); var fmc = furn.GetComponent<MeshCollider>();
            var hammocks = new[] { "A", "B" }.Select(L => Find(seed, "FUR_Seedwing_Hammock_" + L).GetComponent<Renderer>().bounds).ToList();
            var src = fmc.sharedMesh; var v = src.vertices; var tri = src.triangles; var tf = furn.transform;
            var keep = new List<int>(); int removed = 0;
            for (int i = 0; i < tri.Length; i += 3)
            {
                var cen = (tf.TransformPoint(v[tri[i]]) + tf.TransformPoint(v[tri[i + 1]]) + tf.TransformPoint(v[tri[i + 2]])) / 3f;
                var over = new Bounds(new Vector3(12.04f, 3.7f, 14.065f), new Vector3(2.32f, 1.4f, 3.33f));
                if (over.Contains(cen)) { removed++; continue; }
                keep.AddRange(new[] { tri[i], tri[i + 1], tri[i + 2] });
            }
            var m = new Mesh { vertices = v }; m.triangles = keep.ToArray(); m.RecalculateNormals(); m.RecalculateBounds();
            fmc.sharedMesh = SaveDerived(m, SeedwingDerived, "COL_Test_Furnishings_Joined");
            sb.AppendLine($"  COL_Test_Furnishings: the box over both hammocks removed ({removed} of {tri.Length / 3} triangles); its other three boxes kept");
            Physics.SyncTransforms();
            for (int n = 0; n < 2; n++)
            {
                var L = n == 0 ? "A" : "B"; var b = hammocks[n];
                var rig = new GameObject("RIG_Hammock_" + L);
                rig.transform.SetParent(seed.transform.parent, false);
                rig.transform.SetPositionAndRotation(new Vector3(b.center.x, LoungeDeck, b.center.z), Quaternion.identity);
                var rb = rig.AddComponent<Rigidbody>(); rb.isKinematic = true; rb.useGravity = false;
                // Solid up to just under the sag (3.52 m), so it stops walkers (0.47 m is above the step height) while
                // the seat's clickable zone (3.55-3.85 m) sits wholly above it and nothing solid is in the pointer's way.
                var sling = Box(rig.transform, "COL_Hammock_" + L, new Vector3(b.center.x, (LoungeDeck + 3.52f) / 2, b.center.z), new Vector3(b.size.x, 3.52f - LoungeDeck, b.size.z));
                sling.gameObject.layer = FurnitureLayer;
                // Lowest point of the sling, measured: 3.58 m at its middle; the pillow rises towards +Z.
                var origin = new Vector3(b.center.x, 3.58f, b.center.z);
                var seatGo = NewSeat("SEAT_Hammock_" + L, rig.transform, origin, 180, "sloth-q3-hammock-" + L.ToLowerInvariant() + "-seat");
                var pose = new PoseSpec
                {
                    Pelvis = new Vector3(0, 0.06f, 0), PelvisRot = Quaternion.Euler(-32, 0, 0),           // hips tipped back
                    LFoot = new Vector3(-0.11f, 0.28f, 0.84f), RFoot = new Vector3(0.11f, 0.28f, 0.84f),   // legs along the sling
                    FootRot = Quaternion.Euler(-70, 0, 0),
                    LKnee = new Vector3(-0.12f, 0.34f, 0.44f), RKnee = new Vector3(0.12f, 0.34f, 0.44f),
                    Chest = new Vector3(0, 0.42f, -0.40f),                                                  // back resting on the pillow
                };
                // Get off at the foot end, onto clear deck.
                var exit = ClearDeckSpot(new Vector3(b.center.x, LoungeDeck, b.min.z - 0.45f));
                ConfigureSeat(seatGo, pose, exit, 2.6f, new Vector3(0, 0.12f, 0), new Vector3(0.75f, 0.30f, 2.2f), true, true);
                sb.AppendLine($"  {L}: reclining seat at {Fm(origin)} facing -Z (head on the pillow end), solid sling {Fm(sling.size)}, exit {Fm(exit)}, reach 2.6 m");
            }
            return sb.ToString();
        }

        // ---------- Night amber and glow prototype ----------
        // On by default; -slothNoAmber on the command line, or the menu item, gives the earlier night for comparison.
        static bool AmberNight => !Environment.GetCommandLineArgs().Contains("-slothNoAmber") && EditorPrefs.GetBool("SlothQ3AmberNight", true);
        static readonly Color Amber = new Color(1.0f, 0.60f, 0.28f);
        static readonly HashSet<string> AmberSlots = new HashSet<string> { "MAT_Mobile_Lodge", "MAT_Mobile_Bridge", "MAT_Mobile_Seat" };
        // The lit architecture's own light map, tinted amber at the same luminance (0.2126/0.7152/0.0722).
        static Color AmberEmission(Color white) { float lum = 0.2126f * Amber.r + 0.7152f * Amber.g + 0.0722f * Amber.b; return new Color(Amber.r / lum * white.r, Amber.g / lum * white.g, Amber.b / lum * white.b); }

        static Texture2D GlowTexture()
        {
            string path = TerraceDerived + "TEX_Glow_Soft.png";
            if (!File.Exists(path))
            {
                const int N = 128; var t = new Texture2D(N, N, TextureFormat.RGBA32, false);
                for (int y = 0; y < N; y++) for (int x = 0; x < N; x++)
                    {
                        float dx = (x + 0.5f) / N * 2 - 1, dy = (y + 0.5f) / N * 2 - 1, r2 = dx * dx + dy * dy;
                        float a = Mathf.Exp(-r2 / (2 * 0.16f)) - Mathf.Exp(-1 / (2 * 0.16f)); a = Mathf.Clamp01(a / (1 - Mathf.Exp(-1 / (2 * 0.16f))));
                        t.SetPixel(x, y, new Color(1, 1, 1, a));
                    }
                Directory.CreateDirectory(TerraceDerived);
                File.WriteAllBytes(path, t.EncodeToPNG()); UnityEngine.Object.DestroyImmediate(t);
                AssetDatabase.ImportAsset(path);
            }
            var ti = (TextureImporter)AssetImporter.GetAtPath(path);
            ti.textureType = TextureImporterType.Default; ti.alphaIsTransparency = true; ti.mipmapEnabled = true; ti.wrapMode = TextureWrapMode.Clamp; ti.maxTextureSize = 128;
            ti.SetPlatformTextureSettings(new TextureImporterPlatformSettings { name = "Android", overridden = true, maxTextureSize = 128, format = TextureImporterFormat.ASTC_6x6 });
            ti.SaveAndReimport();
            return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        }

        static Material GlowMaterial()
        {
            string path = MatDir + "Night/MAT_Glow_Amber_Night.mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null) { mat = new Material(Shader.Find(MobileShaders.ParticlesAdditive)); AssetDatabase.CreateAsset(mat, path); }
            mat.shader = Shader.Find(MobileShaders.ParticlesAdditive);
            mat.SetTexture("_BaseMap", GlowTexture());
            mat.SetColor("_BaseColor", new Color(Amber.r * 0.55f, Amber.g * 0.55f, Amber.b * 0.55f, 1));
            MobileShaders.SetupKeywordsAndRenderState(mat);
            EditorUtility.SetDirty(mat); return mat;
        }

        static Mesh GlowQuad()
        {
            var m = new Mesh
            {
                vertices = new[] { new Vector3(-0.5f, -0.5f, 0), new Vector3(0.5f, -0.5f, 0), new Vector3(0.5f, 0.5f, 0), new Vector3(-0.5f, 0.5f, 0) },
                uv = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) },
                triangles = new[] { 0, 2, 1, 0, 3, 2 },
            };
            m.RecalculateNormals(); m.RecalculateBounds();
            return SaveDerived(m, TerraceDerived, "MESH_Glow_Quad");
        }

        // Soft glows (camera-facing additive quads with a Gaussian falloff) at the braziers, rattan orbs and
        // firefruit lanterns, and four soft amber point lights without shadows. Built inactive; Night turns it on.
        static string BuildAmberRig(GameObject root)
        {
            var rig = new GameObject("NIGHT_Amber_Prototype"); rig.transform.SetParent(root.transform, false);
            var mat = GlowMaterial(); var quad = GlowQuad();
            var rs = root.GetComponentsInChildren<Renderer>(true);
            int n = 0;
            void Glow(Vector3 p, float size)
            {
                var g = new GameObject($"FX_Glow_{++n:00}"); g.transform.SetParent(rig.transform, false); g.transform.position = p; g.transform.localScale = Vector3.one * size;
                g.AddComponent<MeshFilter>().sharedMesh = quad;
                var mr = g.AddComponent<MeshRenderer>(); mr.sharedMaterial = mat; mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; mr.receiveShadows = false;
                g.AddComponent<BSBillboard>();
            }
            foreach (var r in rs.Where(r => r.name.StartsWith("FUR_06_brazier"))) Glow(new Vector3(r.bounds.center.x, r.bounds.max.y - 0.05f, r.bounds.center.z), 1.1f);
            foreach (var r in rs.Where(r => r.name.StartsWith("FUR_06_rattan_orb"))) Glow(r.bounds.center, 0.9f);
            foreach (var r in rs.Where(r => r.name.StartsWith("ARC_Seedwing_Firefruit"))) Glow(r.bounds.center, 0.8f);
            int glows = n;
            Vector3 C(string name) => rs.First(r => r.name == name).bounds.center;
            var lamps = new (string, Vector3)[]
            {
                ("LGT_Amber_Bar", Q3RevisionProbe.BarBox.center + Vector3.up * 0.8f),
                ("LGT_Amber_Spa", C("ENV_06_spa_water") + Vector3.up * 1.1f),
                ("LGT_Amber_Lounge", SeedwingOffset + new Vector3(0, 2.2f, 0)),
                ("LGT_Amber_Bridge", BridgeEnd + new Vector3(0, 1.6f, 0)),
            };
            foreach (var (name, p) in lamps)
            {
                var l = new GameObject(name).AddComponent<Light>(); l.transform.SetParent(rig.transform, false); l.transform.position = p;
                l.type = LightType.Point; l.color = Amber; l.intensity = 1.4f; l.range = 5.5f; l.shadows = LightShadows.None; l.lightmapBakeType = LightmapBakeType.Realtime;
                l.renderMode = LightRenderMode.ForceVertex;
            }
            foreach (var t in rig.GetComponentsInChildren<Transform>(true)) GameObjectUtility.SetStaticEditorFlags(t.gameObject, 0);
            rig.SetActive(false);
            return $"Night amber prototype: {glows} soft glows (additive, 128 px Gaussian, ASTC 6x6 on Android, {glows * 2} triangles), 4 amber point lights (no shadows, per-vertex); lodge, bridge and seat emission tinted amber at Night\n";
        }

        [MenuItem("Sloth Sanctuary/Q3 Terrace Test/Night amber prototype ON")] static void AmberOn() => SetAmber(true);
        [MenuItem("Sloth Sanctuary/Q3 Terrace Test/Night amber prototype OFF (compare)")] static void AmberOff() => SetAmber(false);
        static void SetAmber(bool on)
        {
            EditorPrefs.SetBool("SlothQ3AmberNight", on);
            var scene = UnityEditor.SceneManagement.EditorSceneManager.OpenScene(ScenePath, UnityEditor.SceneManagement.OpenSceneMode.Single);
            var root = scene.GetRootGameObjects().First(g => g.name == "Q3_Terrace_Test");
            bool night = root.transform.Find("Main_Light").GetComponent<Light>().intensity < 0.5f;
            foreach (var s in AmberSlots) MaterialFor(s, "Night");
            var rig = root.transform.Find("NIGHT_Amber_Prototype"); if (rig) rig.gameObject.SetActive(night && on);
            AssetDatabase.SaveAssets(); UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(scene); UnityEditor.SceneManagement.EditorSceneManager.SaveScene(scene);
            Debug.Log($"[Q3Terrace] Night amber prototype {(on ? "on" : "off")}");
        }
        // ---------- Checks (read-only: the scene is opened, tested and closed without saving) ----------
        public static void InteractionCheckCli()
        {
            try { File.WriteAllText(Path.Combine(EvidenceDir, "q3_interaction_check.txt"), InteractionCheck()); EditorApplication.Exit(0); }
            catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
        }

        static string InteractionCheck()
        {
            var scene = UnityEditor.SceneManagement.EditorSceneManager.OpenScene(ScenePath, UnityEditor.SceneManagement.OpenSceneMode.Single);
            var root = scene.GetRootGameObjects().First(g => g.name == "Q3_Terrace_Test");
            Physics.SyncTransforms();
            var sb = new StringBuilder("Interaction check (editor physics; not a headset result)\n");
            // 1. Each seat: SDK components present, stable id, clickable layer, and the pointer reaches its zone first
            //    from where a player stands to use it.
            foreach (var seat in root.GetComponentsInChildren<BSSeat>(true))
            {
                var go = seat.gameObject; var id = go.GetComponent<BSObjectId>(); var click = go.GetComponent<BoxCollider>();
                var range = new SerializedObject(go.GetComponent<BSPointerRange>()).FindProperty("distance").floatValue;
                var so = new SerializedObject(seat);
                var exit = go.transform.TransformPoint(so.FindProperty("exitPosition").vector3Value);
                bool swing = go.name.Contains("Swing");
                // where a player stands to use it: in front of the cocoon for a swing, beside the sling for a hammock
                var stand = swing ? new Vector3(go.transform.position.x, LoungeDeck, 11.55f) : exit;
                var eye = stand + Vector3.up * 1.6f; var target = click.bounds.center;
                var hits = Physics.RaycastAll(eye, (target - eye).normalized, Vector3.Distance(eye, target) + 0.5f, ~0, QueryTriggerInteraction.Collide).OrderBy(h => h.distance).ToList();
                string first = hits.Count > 0 ? hits[0].collider.name : "nothing";
                bool exitClear = !Physics.CheckCapsule(exit + Vector3.up * 0.45f, exit + Vector3.up * 1.4f, 0.2f, ~0, QueryTriggerInteraction.Ignore);
                bool exitGround = Physics.Raycast(exit + Vector3.up * 0.5f, Vector3.down, out var gh, 1f, ~0, QueryTriggerInteraction.Ignore);
                sb.AppendLine($"  {go.name}: id '{id.Id}', layer {LayerMask.LayerToName(go.layer)}, trigger {click.isTrigger}, reach {range:F1} m; " +
                    $"from {Fm(stand)} the eye is {Vector3.Distance(eye, go.transform.position):F2} m from the seat and the pointer meets {first} first; " +
                    $"exit {Fm(exit)} on {(exitGround ? gh.collider.name : "nothing")}, standing room {(exitClear ? "clear" : "BLOCKED")}; " +
                    $"view {so.FindProperty("viewMode").enumDisplayNames[so.FindProperty("viewMode").enumValueIndex]}, unseat on move {so.FindProperty("unseatOnMove").boolValue}");
            }
            // 2. Swings: released from 12 degrees, and pushed while level, then left alone.
            Physics.simulationMode = SimulationMode.Script;
            foreach (var hinge in root.GetComponentsInChildren<HingeJoint>(true))
            {
                var rb = hinge.GetComponent<Rigidbody>(); var t = rb.transform; var rest = t.rotation; var restPos = t.position;
                void Reset(float deg)
                {
                    t.SetPositionAndRotation(restPos, Quaternion.AngleAxis(deg, Vector3.right) * rest); Physics.SyncTransforms();
                    rb.linearVelocity = Vector3.zero; rb.angularVelocity = Vector3.zero; rb.WakeUp();
                }
                foreach (var bc in t.GetComponentsInChildren<BoxCollider>().Where(c => !c.isTrigger))
                {
                    var others = Physics.OverlapBox(bc.bounds.center, bc.bounds.extents * 1.3f, Quaternion.identity, ~0, QueryTriggerInteraction.Ignore).Where(c => !c.transform.IsChildOf(t)).Select(c => c.name).Distinct();
                    sb.AppendLine($"  {t.name}/{bc.name}: other solid colliders within 30% of it: {string.Join(", ", others.DefaultIfEmpty("none"))}");
                }
                foreach (var (label, angle, push) in new[] { ("released from +12 deg", 12f, 0f), ("pushed once while level (40 N s at the seat, about a firm shove)", 0f, 40f) })
                {
                    Reset(angle);
                    if (push > 0) rb.AddForceAtPosition(Vector3.back * push, restPos + Vector3.down * 3.07f, ForceMode.Impulse);
                    sb.AppendLine($"    (sleep threshold {rb.sleepThreshold}, damper {hinge.spring.damper}, useSpring {hinge.useSpring}, centre of mass {Fm(rb.centerOfMass)}, inertia {Fm(rb.inertiaTensor)})");
                    float maxA = 0, settle = -1, period = -1; float prev = angle, lastCross = -1; int crosses = 0;
                    const float dt = 0.02f; var band = new float[6];
                    for (int i = 1; i <= 1500; i++)
                    {
                        Physics.Simulate(dt);
                        float a = Vector3.SignedAngle(rest * Vector3.up, rb.rotation * Vector3.up, Vector3.right);
                        maxA = Mathf.Max(maxA, Mathf.Abs(a));
                        if (Mathf.Sign(a) != Mathf.Sign(prev) && prev != 0) { crosses++; if (lastCross >= 0 && crosses == 3) period = i * dt - lastCross; if (crosses == 1) lastCross = i * dt; }
                        if (Mathf.Abs(a) >= 1f || rb.angularVelocity.magnitude >= 0.02f) settle = -1; else if (settle < 0 && i * dt > 1) settle = i * dt;
                        prev = a;
                        int sec = Mathf.FloorToInt(i * dt / 5f); if (sec < band.Length) band[sec] = Mathf.Max(band[sec], Mathf.Abs(a));
                    }
                    float drift = Vector3.Distance(rb.position, restPos);
                    sb.AppendLine($"  {t.name} {label}: largest swing {maxA:F1} deg (limit 15), period {(period > 0 ? period.ToString("F2", CultureInfo.InvariantCulture) + " s" : "n/a")}, level within 1 deg after {(settle > 0 ? settle.ToString("F1", CultureInfo.InvariantCulture) + " s" : "more than 30 s")}, axle drift {drift * 1000:F1} mm; largest angle in each 5 s: {string.Join(" / ", band.Select(x => x.ToString("F1", CultureInfo.InvariantCulture)))}");
                }
                // Damper study (release from 12 deg, default sleep threshold unless stated): where it comes to rest.
                if (t.name.EndsWith("A"))
                {
                    var built = hinge.spring;
                    foreach (var (damper, sleep) in new[] { (200f, 0.005f), (200f, 0f), (400f, 0.005f), (600f, 0.005f), (1200f, 0.005f) })
                    {
                        hinge.spring = new JointSpring { spring = 0, damper = damper, targetPosition = 0 }; rb.sleepThreshold = sleep; Reset(12);
                        float under1 = -1; float a = 0;
                        for (int i = 1; i <= 1500; i++) { Physics.Simulate(0.02f); a = Vector3.SignedAngle(rest * Vector3.up, rb.rotation * Vector3.up, Vector3.right); if (Mathf.Abs(a) > 1f) under1 = -1; else if (under1 < 0) under1 = i * 0.02f; }
                        sb.AppendLine($"    damper {damper}, sleep threshold {sleep}: after 30 s at {a:F2} deg, asleep {rb.IsSleeping()}, within 1 deg from {(under1 > 0 ? under1.ToString("F1", CultureInfo.InvariantCulture) + " s" : "never")}");
                    }
                    hinge.spring = built; rb.sleepThreshold = 0.005f;
                }
                t.SetPositionAndRotation(restPos, rest);
            }
            Physics.simulationMode = SimulationMode.FixedUpdate;
            // 3. Night amber prototype cost.
            var amber = root.transform.Find("NIGHT_Amber_Prototype");
            if (amber)
            {
                var glow = amber.GetComponentsInChildren<MeshRenderer>(true);
                var lights = amber.GetComponentsInChildren<Light>(true);
                sb.AppendLine($"  Night amber prototype: {glow.Length} glow quads, {lights.Length} lights ({string.Join(", ", lights.Select(l => l.name + " " + l.renderMode))}), active now {amber.gameObject.activeSelf}");
                var tex = (Texture2D)glow[0].sharedMaterial.GetTexture("_BaseMap");
                var ti = (TextureImporter)AssetImporter.GetAtPath(AssetDatabase.GetAssetPath(tex));
                var android = ti.GetPlatformTextureSettings("Android");
                sb.AppendLine($"  glow texture {tex.width}x{tex.height}, Android {android.format} max {android.maxTextureSize}, shader {glow[0].sharedMaterial.shader.name}");
            }
            UnityEditor.SceneManagement.EditorSceneManager.NewScene(UnityEditor.SceneManagement.NewSceneSetup.EmptyScene, UnityEditor.SceneManagement.NewSceneMode.Single); // close without saving
            return sb.ToString();
        }
    }
}
