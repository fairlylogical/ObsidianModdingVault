// MamanHead: adds the Maman Brigitte head (from maman_brigitte_separated.blend) as an extra
// Human female face in character creation. Code-only Owlcat modification: no asset bundle,
// mesh and textures are read from <mod>/Content at runtime.
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using HarmonyLib;
using Kingmaker.Blueprints;
using Kingmaker.Blueprints.CharGen;
using Kingmaker.Blueprints.Classes;
using Kingmaker.Blueprints.JsonSystem;
using Kingmaker.BundlesLoading;
using Kingmaker.Modding;
using Kingmaker.ResourceLinks;
using Kingmaker.Visual.CharacterSystem;
using UnityEngine;

namespace MamanHeadMod
{
    public static class MamanHead
    {
        const string NewEeId = "e7d1237003264f668825fd88476f89af";      // never change: saves store it
        const string NewEeName = "EE_Head_Maman_F_HM";
        const string DonorEeId = "971d4ec9ff97af447b415c8eb4c5b0b5";     // EE_Head01_F_HM
        const string HumanRaceId = "0a5d473ead98b0646b94495af250fdc4";
        const int NewLayer = 51;                                         // above haircuts/beards (50), below 100

        static OwlcatModification s_Mod;
        static EquipmentEntity s_Ee;
        static Texture2D s_HeadDiffuse;

        [OwlcatModificationEnterPoint]
        public static void Init(OwlcatModification mod)
        {
            s_Mod = mod;
            new Harmony(mod.Manifest.UniqueName).PatchAll(Assembly.GetExecutingAssembly());
            Info("patched");
        }

        // ---------- EE creation ----------

        [HarmonyPatch(typeof(BlueprintsCache), nameof(BlueprintsCache.Init))]
        static class AfterBlueprints
        {
            static void Postfix()
            {
                try { Create(); }
                catch (Exception e) { Error("create: " + e); }
            }
        }

        static void Create()
        {
            if (s_Ee != null) return;
            var donor = ResourcesLibrary.TryGetResource<EquipmentEntity>(DonorEeId, true, true);
            if (donor == null) { Error("donor EE not found " + DonorEeId); return; }
            var ee = UnityEngine.Object.Instantiate(donor);
            ee.name = NewEeName;
            ee.hideFlags = HideFlags.DontUnloadUnusedAsset;
            Register(NewEeId, ee);          // register first: a missing EE throws on equip
            s_Ee = ee;
            Customize(ee);
        }

        static void Customize(EquipmentEntity ee)
        {
            var headPart = ee.BodyParts.FirstOrDefault(p => p.Type == BodyPartType.Head && p.RendererPrefab != null);
            if (headPart == null) { Error("donor has no Head part"); return; }
            var template = headPart.RendererPrefab;
            var material = headPart.Material;

            var data = MeshFile.Read(Path.Combine(s_Mod.Path, "Content", "MamanHead.bin"));
            s_HeadDiffuse = LoadTex("MamanHead_Head_D.png", false);
            var headTex = Describe(s_HeadDiffuse, LoadTex("MamanHead_Head_N.png", true), LoadTex("MamanHead_Head_M.png", true));
            var hairTex = Describe(LoadTex("MamanHead_Hair_D.png", false), LoadTex("MamanHead_Hair_N.png", true), LoadTex("MamanHead_Hair_M.png", true));

            headPart.RendererPrefab = BuildRenderer(template, data, data.Parts["Head"], "MamanHead_Head");
            headPart.Textures = new List<CharacterTextureDescription> { headTex };

            ee.BodyParts.RemoveAll(p => p.Type == BodyPartType.HeadBottom || p.Type == BodyPartType.Ears
                                        || p.Type == BodyPartType.Lashes || p.Type == BodyPartType.Eyes);
            ee.BodyParts.Add(new BodyPart
            {
                Type = BodyPartType.Hair,
                RendererPrefab = BuildRenderer(template, data, data.Parts["Hair"], "MamanHead_Hair"),
                Material = material,
                Textures = new List<CharacterTextureDescription> { hairTex },
            });
            ee.HideBodyParts |= BodyPartType.Hair | BodyPartType.Brows;
            ee.Layer = NewLayer;

            Info(ee.name + " Layer=" + ee.Layer + " Hide=" + ee.HideBodyParts);
            foreach (var p in ee.BodyParts)
                Info("  " + p.Type + " mesh=" + (p.RendererPrefab != null ? p.RendererPrefab.name : "-") + " tex="
                     + string.Join(",", p.Textures.Where(t => t.DiffuseTexture != null)
                           .Select(t => t.DiffuseTexture.name + ":" + t.DiffuseTexture.width + "x" + t.DiffuseTexture.height).ToArray()));
        }

        static CharacterTextureDescription Describe(Texture2D d, Texture2D n, Texture2D m)
        {
            // no ramp: the CC skin colour does not tint this face (it still tints the body)
            return new CharacterTextureDescription
            {
                ActiveTexture = d, DiffuseTexture = d, NormalTexture = n, MaskTexture = m,
                DiffuseActive = true, NormalActive = true, MaskActive = true,
            };
        }

        // Clone of the donor Head renderer object with our mesh; bones not on the donor get
        // placeholder Transforms (the character matches bones by name, bind poses come from the mesh).
        static GameObject BuildRenderer(GameObject template, MeshFile file, MeshFile.Part part, string name)
        {
            var go = UnityEngine.Object.Instantiate(template);
            go.name = name;
            UnityEngine.Object.DontDestroyOnLoad(go);
            foreach (var r in go.GetComponentsInChildren<Renderer>(true)) r.enabled = false;   // keep active
            var smr = go.GetComponentInChildren<SkinnedMeshRenderer>(true);

            var byName = new Dictionary<string, Transform>();
            foreach (var t in go.GetComponentsInChildren<Transform>(true))
                if (!byName.ContainsKey(t.name)) byName[t.name] = t;
            var bones = new Transform[file.BoneNames.Length];
            for (int i = 0; i < bones.Length; i++)
            {
                Transform t;
                if (!byName.TryGetValue(file.BoneNames[i], out t))
                {
                    t = new GameObject(file.BoneNames[i]).transform;
                    t.SetParent(go.transform, false);
                    byName[t.name] = t;
                }
                bones[i] = t;
            }

            var mesh = new Mesh { name = name };
            mesh.vertices = part.Vertices;
            mesh.normals = part.Normals;
            mesh.uv = part.Uv;
            mesh.boneWeights = part.Weights;
            mesh.triangles = part.Triangles;
            mesh.bindposes = file.BindPoses;
            mesh.RecalculateTangents();
            mesh.RecalculateBounds();
            mesh.hideFlags = HideFlags.DontUnloadUnusedAsset;
            smr.sharedMesh = mesh;
            smr.bones = bones;
            Transform root;
            smr.rootBone = byName.TryGetValue("Pelvis", out root) ? root : bones[0];
            Info(name + " mesh verts=" + mesh.vertexCount + " min=" + mesh.bounds.min.ToString("F3")
                 + " max=" + mesh.bounds.max.ToString("F3") + " bones=" + bones.Length);
            return go;
        }

        static Texture2D LoadTex(string file, bool linear)
        {
            var bytes = File.ReadAllBytes(Path.Combine(Path.Combine(s_Mod.Path, "Content"), file));
            var tmp = new Texture2D(2, 2, TextureFormat.RGBA32, false, false);
            if (!tmp.LoadImage(bytes)) throw new Exception("cannot decode " + file);
            Texture2D tex = tmp;
            if (linear)
            {
                tex = new Texture2D(tmp.width, tmp.height, TextureFormat.RGBA32, false, true);
                tex.SetPixels32(tmp.GetPixels32());
                tex.Apply(false, false);
                UnityEngine.Object.Destroy(tmp);
            }
            tex.name = Path.GetFileNameWithoutExtension(file);
            tex.wrapMode = TextureWrapMode.Clamp;
            tex.filterMode = FilterMode.Bilinear;
            tex.hideFlags = HideFlags.DontUnloadUnusedAsset;
            return tex;
        }

        static void Register(string id, UnityEngine.Object resource)
        {
            var type = AccessTools.Inner(typeof(ResourcesLibrary), "LoadedResource");
            var entry = Activator.CreateInstance(type, new object[] { resource });
            AccessTools.Field(type, "RequestCounter").SetValue(entry, 1);
            AccessTools.Field(type, "HandleCounter").SetValue(entry, 1);
            ((IDictionary)AccessTools.Field(typeof(ResourcesLibrary), "s_LoadedResources").GetValue(null))[id] = entry;
        }

        [HarmonyPatch(typeof(BundlesLoadService), nameof(BundlesLoadService.HasLocation))]
        static class AllowPreload
        {
            static void Postfix(string assetId, ref bool __result)
            {
                if (!__result && assetId == NewEeId) __result = true;
            }
        }

        // ---------- face list: Human female only ----------

        [HarmonyPatch(typeof(CustomizationOptions), nameof(CustomizationOptions.Heads), MethodType.Getter)]
        static class AddToFaceList
        {
            static readonly FieldInfo Cache = AccessTools.Field(typeof(CustomizationOptions), "m_HeadsCache");

            static void Postfix(CustomizationOptions __instance, ref EquipmentEntityLink[] __result)
            {
                try
                {
                    if (__result == null || __result.Any(l => l != null && l.AssetId == NewEeId)) return;
                    // the Human female list object is shared by several races: compare the instance
                    var race = ResourcesLibrary.TryGetBlueprint<BlueprintRace>(HumanRaceId);
                    if (race == null || !ReferenceEquals(race.FemaleOptions, __instance)) return;
                    if (s_Ee == null) Create();
                    if (s_Ee == null) return;
                    var list = __result.ToList();
                    list.Add(new EquipmentEntityLink { AssetId = NewEeId });
                    __result = list.ToArray();
                    Cache.SetValue(__instance, __result);
                    Info("added to Human female face list, count=" + __result.Length);
                }
                catch (Exception e) { Error("heads: " + e); }
            }
        }

        // ---------- keep haircut/armor Head textures (drawn for vanilla UVs) off this face ----------

        [HarmonyPatch(typeof(Character), "MergeOverlays")]
        static class FilterHeadOverlays
        {
            static void Prefix(List<BodyPart> overlayBodyParts)
            {
                if (overlayBodyParts == null || s_HeadDiffuse == null) return;
                bool ours = overlayBodyParts.Any(p => p != null && p.Type == BodyPartType.Head && IsOurs(p));
                if (!ours) return;
                if (overlayBodyParts.Any(p => p != null && p.Type == BodyPartType.Head && !IsOurs(p) && p.RendererPrefab != null))
                    return;   // another Head mesh wins (e.g. a full helmet): leave it alone
                int n = overlayBodyParts.RemoveAll(p => p != null && p.Type == BodyPartType.Head && !IsOurs(p));
                if (n > 0) Info("dropped " + n + " foreign Head overlay(s)");
            }

            static bool IsOurs(BodyPart p)
            {
                return p.Textures != null && p.Textures.Any(t => t != null && t.DiffuseTexture == s_HeadDiffuse);
            }
        }

        static void Info(string s) { s_Mod.Logger.Log("[MamanHead] " + s); }
        static void Error(string s) { s_Mod.Logger.Error("[MamanHead] ERROR " + s); }
    }

    // Binary written by tools/convert_maman.py
    class MeshFile
    {
        public class Part
        {
            public Vector3[] Vertices, Normals;
            public Vector2[] Uv;
            public BoneWeight[] Weights;
            public int[] Triangles;
        }

        public string[] BoneNames;
        public Matrix4x4[] BindPoses;
        public Dictionary<string, Part> Parts = new Dictionary<string, Part>();

        public static MeshFile Read(string path)
        {
            var f = new MeshFile();
            using (var r = new BinaryReader(File.OpenRead(path)))
            {
                if (new string(r.ReadChars(4)) != "MHB1") throw new Exception("bad file " + path);
                int nb = r.ReadInt32();
                f.BoneNames = new string[nb];
                f.BindPoses = new Matrix4x4[nb];
                for (int i = 0; i < nb; i++)
                {
                    f.BoneNames[i] = Str(r);
                    var m = new Matrix4x4();
                    for (int row = 0; row < 4; row++)
                        for (int col = 0; col < 4; col++)
                            m[row, col] = r.ReadSingle();
                    f.BindPoses[i] = m;
                }
                int np = r.ReadInt32();
                for (int k = 0; k < np; k++)
                {
                    var name = Str(r);
                    int nv = r.ReadInt32();
                    var p = new Part
                    {
                        Vertices = new Vector3[nv], Normals = new Vector3[nv],
                        Uv = new Vector2[nv], Weights = new BoneWeight[nv],
                    };
                    for (int i = 0; i < nv; i++) p.Vertices[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                    for (int i = 0; i < nv; i++) p.Normals[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                    for (int i = 0; i < nv; i++) p.Uv[i] = new Vector2(r.ReadSingle(), r.ReadSingle());
                    var bi = new int[nv * 4];
                    for (int i = 0; i < bi.Length; i++) bi[i] = r.ReadInt32();
                    for (int i = 0; i < nv; i++)
                        p.Weights[i] = new BoneWeight
                        {
                            boneIndex0 = bi[i * 4], boneIndex1 = bi[i * 4 + 1], boneIndex2 = bi[i * 4 + 2], boneIndex3 = bi[i * 4 + 3],
                            weight0 = r.ReadSingle(), weight1 = r.ReadSingle(), weight2 = r.ReadSingle(), weight3 = r.ReadSingle(),
                        };
                    int nt = r.ReadInt32();
                    p.Triangles = new int[nt * 3];
                    for (int i = 0; i < p.Triangles.Length; i++) p.Triangles[i] = r.ReadInt32();
                    f.Parts[name] = p;
                }
            }
            return f;
        }

        static string Str(BinaryReader r)
        {
            int n = r.ReadInt32();
            return System.Text.Encoding.UTF8.GetString(r.ReadBytes(n));
        }
    }
}
