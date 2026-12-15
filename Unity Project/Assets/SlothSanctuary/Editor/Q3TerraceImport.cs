// Import rules for the Q3-07 rill terrace exchange assets (Quest3/Water/TEST.md, steps 2 and 5).
// Applies only under Assets/SlothSanctuary/Q3_Terrace/ and Assets/SlothSanctuary/Seedwing/ (Seedwing Quest_Test.md, step 2).
using UnityEditor;
using UnityEngine;

namespace SlothSanctuary.EditorTools
{
    public class Q3TerraceImport : AssetPostprocessor
    {
        public const string Root = "Assets/SlothSanctuary/Q3_Terrace/";
        public const string SeedwingRoot = "Assets/SlothSanctuary/Seedwing/";
        bool Ours => assetPath.StartsWith(Root) || assetPath.StartsWith(SeedwingRoot);

        void OnPreprocessModel()
        {
            if (!Ours) return;
            var m = (ModelImporter)assetImporter;
            m.useFileScale = true;
            m.globalScale = 1f;
            m.bakeAxisConversion = false;
            m.importNormals = ModelImporterNormals.Import;
            m.importTangents = ModelImporterTangents.CalculateMikk;
            m.importBlendShapes = false;
            m.importVisibility = false;
            m.importCameras = false;
            m.importLights = false;
            m.importAnimation = false;
            m.animationType = ModelImporterAnimationType.None;
            m.addCollider = false;
            m.generateSecondaryUV = false;
            m.meshCompression = ModelImporterMeshCompression.Off;
            m.optimizeMeshPolygons = true;
            m.optimizeMeshVertices = true;
            m.weldVertices = false; // keep authored seams, UVs and colours exactly
            m.isReadable = true;    // validation reads UVs and colours; harmless for a test rig
            m.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
            m.materialLocation = ModelImporterMaterialLocation.InPrefab;
            m.sortHierarchyByName = false;
        }

        void OnPreprocessTexture()
        {
            if (!Ours) return;
            var t = (TextureImporter)assetImporter;
            string file = System.IO.Path.GetFileNameWithoutExtension(assetPath);
            bool normal = file == "TEX_Q3_RippleN" || file == "TEX_Normal";
            t.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
            t.sRGBTexture = !normal;
            t.alphaSource = TextureImporterAlphaSource.FromInput;
            t.alphaIsTransparency = file == "TEX_Q3_Skin" || file == "TEX_Q3_Glints";
            t.mipmapEnabled = true;
            t.wrapMode = TextureWrapMode.Repeat;
            t.filterMode = FilterMode.Trilinear;
            t.anisoLevel = 2;
            t.maxTextureSize = 2048;
            var android = t.GetPlatformTextureSettings("Android");
            android.overridden = true;
            android.maxTextureSize = 2048;
            android.format = normal ? TextureImporterFormat.ASTC_4x4 : TextureImporterFormat.ASTC_6x6;
            android.compressionQuality = 50;
            t.SetPlatformTextureSettings(android);
        }
    }
}
