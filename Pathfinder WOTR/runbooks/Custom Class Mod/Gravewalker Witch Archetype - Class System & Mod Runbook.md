---
title: Gravewalker Witch Archetype - Class System & Mod Runbook
game: "Pathfinder: Wrath of the Righteous"
created: 2026-12-02
status: v0.1.0 builds and is installed; NOT tested in game yet
tags:
  - pathfinder-wotr
  - modding
  - umm
  - harmony
  - blueprints
  - archetype
  - witch
---

# Gravewalker Witch Archetype - Class System & Mod Runbook

Code-built UMM mod that adds the Ultimate Magic **Gravewalker** witch archetype ([d20pfsrd](https://www.d20pfsrd.com/classes/base-classes/witch/archetypes/paizo-witch-archetypes/gravewalker/)) to WotR. The vanilla **Hex Channeler** archetype (`HexChannelerWitchArchetype`, `191b4be2152fde541ac8984c7f36e91d`) was the reference.

> [!warning] Static findings
> Everything below comes from the decompiled code and `blueprints.zip`. The mod compiles with 0 errors and 0 warnings and is installed, but **it has not been tested in game**. Where an in-game test disagrees, trust the test.

Machine paths used in this session:
- Game: `C:\Program Files (x86)\Steam\steamapps\common\Pathfinder Second Adventure`
- Decomp: `C:\Users\lndr\mods\pathfinder_mods\exported\decomp\Assembly-CSharp`
- Mod project: `C:\Users\lndr\mods\pathfinder_mods\GravewalkerMod`
- Blueprints: `<game>\blueprints.zip` (one `.jbp` JSON per blueprint)

---

## Part 1 - Findings: how the class system works

### 1.1 Blueprints
- Every class, archetype, feature, buff, ability and area effect is a blueprint stored as a `.jbp` JSON file in `blueprints.zip`. A blueprint has an `AssetId` GUID and a `Data` object whose `$type` names the C# class.
- To find things, build a GUID → path index of the zip (for example by unzipping and grepping `"AssetId"`), then read the JSON of the referenced blueprints.
- References between blueprints are strings like `"!bp_<guid>"` in JSON and `Blueprint*Reference` objects in C#. Private fields such as `m_Archetypes`, `m_Buff` and `m_Facts` hold these references.
- Behaviour comes from the **components** array (`ComponentsArray`): `AddFacts`, `AddKnownSpell`, `AbilityEffectRunAction`, `ContextRankConfig` and so on.

### 1.2 Class → archetype → level entries
- `BlueprintCharacterClass` has a `Progression` (`LevelEntry[]` of features by level), a `Spellbook`, and `m_Archetypes` (`BlueprintArchetypeReference[]`).
- `BlueprintArchetype` changes the progression with two `LevelEntry[]` lists:
  - `RemoveFeatures`: features of the base class removed at a level, such as a selection feature to drop one hex pick.
  - `AddFeatures`: features granted at a level.
- A `LevelEntry` is `{ Level, m_Features[] }`. Set the features with `LevelEntry.SetFeatures(...)`.
- Archetype text is in `LocalizedName`, `LocalizedDescription` and `LocalizedDescriptionShort`.
- To add an archetype, append its reference to the class's `m_Archetypes`. Character creation then lists it.

### 1.3 Witch specifics
| Thing | Blueprint | GUID |
|---|---|---|
| Witch class | `WitchClass` | `1b9873f1e7bfe5449bc84d03e9c8e3cc` |
| Hex selection | `WitchHexSelection` | `9846043cf51251a4897728ed6e24e76f` |
| Familiar selection | `WitchFamiliarSelection` | `29a333b7ccad3214ea3a51943fa0d8e9` |
| Hex Channeler archetype (reference) | `HexChannelerWitchArchetype` | `191b4be2152fde541ac8984c7f36e91d` |

- Hexes come from `WitchHexSelection` at level 1 and every even level (2, 4, 6 … 20). An archetype that "replaces the hex at level N" puts `WitchHexSelection` in `RemoveFeatures` at level N.
- **Familiar removal precedent:** the vanilla Ley Line Guardian archetype removes `WitchFamiliarSelection` at level 1. Gravewalker's Spell Poppet does the same.
- **Patron spells** are features with an `AddKnownSpell` component (class + spell + spell level) granted at even levels. Extra patron-style spells can be added as more `AddKnownSpell` features in `AddFeatures`.
- **Hex DC/CL:** hex abilities carry a `ContextSetAbilityParams` component that sets the DC and caster level. Copying the one from the Misfortune hex ability (`46cf5c995494e784c8d9a1696f9c61a7`) gives a new ability the hex DC.

### 1.4 Engine facts used by the mod
- **Command Undead** (`0b101dd5618591e478f825f0eef155b4`, buff `7cd727ddd4cc4be498720e45f0c1f6f4`) works through a `ChangeFaction` component with `ToCaster` and `m_AllowDirectControl`. `ChangeFaction` retains `PreventDirectControl` on the unit, so the controlled unit is AI-driven.
- **Area size is fixed:** `BlueprintAbilityAreaEffect.Size` is static, so an aura that grows with level needs one area blueprint (plus buff and feature) per radius tier. Each new tier removes the previous one with `RemoveFeatureOnApply`.
- **Aura plumbing:** feature `AuraFeatureComponent` → buff with `AddAreaEffect` → area with `AbilityAreaEffectBuff` → effect buff on units inside.
- **Channel energy descriptors:** `IncreaseSpellDescriptorDC` with `SpellDescriptor.ChannelNegativeHarm` (bit 56) raises channel DC. `SavingThrowBonusAgainstDescriptor` with `ChannelPositiveHarm` gives saves against positive channel.
- **"Is in my aura" target check:** `AbilityTargetHasFact` with `FromCaster = true` on the aura effect buff.
- **Metamagic toggles:** the `AutoMetamagic` component applies a metamagic to matching abilities. Its static `ShouldApplyTo(AutoMetamagic c, BlueprintAbility ability, AbilityData data)` can be filtered with a Harmony postfix. Reach works on touch spells.
- **Not in the game:** Control Undead (spell), Magic Jar, turn resistance. The mod adds Control Undead, approximates Magic Jar as direct control, and replaces turn resistance with a save bonus.
- `AnimationStyle` on abilities is obsolete; leave it unset.
- Name clash: `AbilityRange` exists in both `Kingmaker.UI.AbilityTarget` and `Kingmaker.UnitLogic.Abilities.Blueprints`. Don't import the UI namespace.

### 1.5 Creating blueprints in code (no BlueprintCore)
1. Patch `BlueprintsCache.Init` with a Harmony postfix (`Priority.Last`, run once).
2. `new T { name, AssetGuid }`, set `ComponentsArray = []`, call `ResourcesLibrary.BlueprintsCache.AddCachedBlueprint(guid, bp)`, then `bp.OnEnable()`.
3. Set private serialized fields by reflection (`AccessTools.Field`).
4. Each component needs a unique `name` and `OwnerBlueprint = bp`.
5. Text: create `LocalizedString { Key }` and serve the keys with a Harmony prefix on `LocalizationPack.GetText`.
6. **Use fixed GUIDs.** Saves reference blueprints by GUID; changing one breaks existing characters.

---

## Part 2 - Feature mapping (v0.1.0)

| Level | Tabletop | In game | Replaces |
|---|---|---|---|
| 1 | Spell Poppet | Description-only feature | Familiar |
| 1–20 | Aura of Desecration 20 → 70 ft | 11 tiers (levels 1, 3, 5 … 19, and 20 = 70 ft). Inside: +1 DC to negative channel; +1 profane save bonus vs positive channel (stands in for turn resistance) | 1st-level hex |
| 3 | Deliver Touch Spells | Toggle: free Reach Spell on witch **touch** spells. The full-round action cost isn't modeled | — |
| 4 | Bonethrall | Su, undead inside your aura, Will vs hex DC. Fail → joins your side (AI, like Command Undead). Mindless: permanent; intelligent: 1 day. Total HD ≤ witch level | 4th-level hex |
| 8 | Possess Undead | Direct control of your own bonethrall inside your aura for 1 min/level; your body can't act or move; the minion gets an End Possession free action | 8th-level hex |
| 4/6/12/14/16 | Patron spells | Added on top of the patron: Command Undead (2), Animate Dead (3), Create Undead (6), Control Undead (7, new), Create Greater Undead (8) | — |

**Known risks:** a possessed non-party unit may not be selectable; bonethralls are probably left behind on area change; the aura has an empty FX link; the strings patch hasn't been checked in game.

---

## Part 3 - Runbook: recreate the mod

### 3.1 Prerequisites
- Unity Mod Manager installed for WotR (it provides `UnityModManager.dll` and `0Harmony.dll` under `Wrath_Data\Managed\UnityModManager`).
- .NET SDK with the .NET Framework 4.8 reference assemblies (`C:\Program Files (x86)\Reference Assemblies\Microsoft\Framework\.NETFramework\v4.8`).

### 3.2 Layout
```
GravewalkerMod/
  Info.json
  README.md
  src/
    Gravewalker.csproj
    Main.cs          UMM entry + BlueprintsCache.Init postfix
    Bp.cs            blueprint helpers + localization patch
    Components.cs    custom components + AutoMetamagic filter
    Gravewalker.cs   all archetype blueprints
```

### 3.3 Steps
1. Create the folders above and paste each file from 3.4. If the game is elsewhere, fix the `<Managed>` path in the csproj.
2. Build:
   ```
   cd GravewalkerMod/src
   dotnet build -c Release
   ```
   Output: `src/bin/Gravewalker.dll`.
3. Install by copying `Info.json` and `src/bin/Gravewalker.dll` to `<game>\Mods\Gravewalker\`.
4. Start the game and enable "Gravewalker (Witch Archetype)" in UMM. The UMM log should show `Gravewalker archetype added to Witch`; on failure it logs `Failed to build Gravewalker:` with the exception.
5. Test in game:
   - [ ] Archetype appears for Witch; name and description aren't blank keys.
   - [ ] Level 1: no familiar or hex pick; Spell Poppet + Aura (20 ft).
   - [ ] Aura icon on the witch; nearby units get the effect buff.
   - [ ] Aura grows at 3rd level and only one aura icon remains.
   - [ ] Deliver Touch: touch spells become ranged; other spells unchanged.
   - [ ] Bonethrall: only undead in aura; target changes side; HD cap message.
   - [ ] Possess: minion controllable; witch frozen; End Possession and expiry restore both.
   - [ ] Patron spells at 4/6/12/14/16.
   - [ ] Save/reload with a bonethrall and during possession.

### 3.4 Source files

#### Info.json
```json
{
  "Id": "Gravewalker",
  "DisplayName": "Gravewalker (Witch Archetype)",
  "Author": "lndr",
  "Version": "0.1.0",
  "ManagerVersion": "0.23.0",
  "Requirements": [],
  "AssemblyName": "Gravewalker.dll",
  "EntryMethod": "Gravewalker.Main.Load"
}

```

#### src/Gravewalker.csproj
```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net48</TargetFramework>
    <AssemblyName>Gravewalker</AssemblyName>
    <LangVersion>7.3</LangVersion>
    <Nullable>disable</Nullable>
    <GenerateAssemblyInfo>false</GenerateAssemblyInfo>
    <AppendTargetFrameworkToOutputPath>false</AppendTargetFrameworkToOutputPath>
    <OutputPath>bin</OutputPath>
    <FrameworkPathOverride>C:\Program Files (x86)\Reference Assemblies\Microsoft\Framework\.NETFramework\v4.8</FrameworkPathOverride>
    <Managed>C:\Program Files (x86)\Steam\steamapps\common\Pathfinder Second Adventure\Wrath_Data\Managed</Managed>
  </PropertyGroup>
  <ItemGroup>
    <Reference Include="$(Managed)\Assembly-CSharp.dll" Private="false" />
    <Reference Include="$(Managed)\Owlcat.Runtime.Core.dll" Private="false" />
    <Reference Include="$(Managed)\UnityEngine.dll" Private="false" />
    <Reference Include="$(Managed)\UnityEngine.CoreModule.dll" Private="false" />
    <Reference Include="$(Managed)\UnityEngine.IMGUIModule.dll" Private="false" />
    <Reference Include="$(Managed)\UnityModManager\UnityModManager.dll" Private="false" />
    <Reference Include="$(Managed)\UnityModManager\0Harmony.dll" Private="false" />
  </ItemGroup>
</Project>
```

#### src/Main.cs
```csharp
// Gravewalker: Witch archetype from Ultimate Magic, built in code when the game loads its blueprints.
// See Gravewalker.cs for the blueprints and README.md for how each feature maps to the game.
using System;
using HarmonyLib;
using Kingmaker.Blueprints.JsonSystem;
using UnityModManagerNet;

namespace Gravewalker
{
    public static class Main
    {
        internal static UnityModManager.ModEntry.ModLogger Log;
        static bool s_Built;

        public static bool Load(UnityModManager.ModEntry modEntry)
        {
            Log = modEntry.Logger;
            new Harmony(modEntry.Info.Id).PatchAll(typeof(Main).Assembly);
            return true;
        }

        [HarmonyPatch(typeof(BlueprintsCache), nameof(BlueprintsCache.Init))]
        static class BlueprintsCache_Init_Patch
        {
            [HarmonyPriority(Priority.Last)]
            static void Postfix()
            {
                if (s_Built) return;
                s_Built = true;
                try
                {
                    GravewalkerArchetype.Build();
                    Log.Log("Gravewalker archetype added to Witch");
                }
                catch (Exception e)
                {
                    Log.Error("Failed to build Gravewalker: " + e);
                }
            }
        }
    }
}
```

#### src/Bp.cs
```csharp
// Small helpers for creating blueprints in code (no BlueprintCore dependency).
using System;
using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using Kingmaker.Blueprints;
using Kingmaker.Blueprints.Facts;
using Kingmaker.ElementsSystem;
using Kingmaker.Localization;
using UnityEngine;

namespace Gravewalker
{
    internal static class Bp
    {
        public static T Get<T>(string guid) where T : SimpleBlueprint
        {
            var bp = ResourcesLibrary.TryGetBlueprint(BlueprintGuid.Parse(guid)) as T;
            if (bp == null) throw new Exception($"Blueprint {guid} ({typeof(T).Name}) not found");
            return bp;
        }

        public static T Create<T>(string name, string guid) where T : SimpleBlueprint, new()
        {
            var bp = new T { name = name, AssetGuid = BlueprintGuid.Parse(guid) };
            if (bp is BlueprintScriptableObject so) so.ComponentsArray = new BlueprintComponent[0];
            ResourcesLibrary.BlueprintsCache.AddCachedBlueprint(bp.AssetGuid, bp);
            bp.OnEnable();
            return bp;
        }

        public static TRef Ref<TRef>(SimpleBlueprint bp) where TRef : BlueprintReferenceBase, new()
            => bp.ToReference<TRef>();

        public static TRef Ref<TRef>(string guid) where TRef : BlueprintReferenceBase, new()
            => BlueprintReferenceBase.CreateTyped<TRef>(Get<SimpleBlueprint>(guid));

        public static void AddComponents(BlueprintScriptableObject bp, params BlueprintComponent[] comps)
        {
            var list = bp.ComponentsArray.ToList();
            foreach (var c in comps)
            {
                c.name = $"${c.GetType().Name}${Guid.NewGuid():N}";
                c.OwnerBlueprint = bp;
                list.Add(c);
            }
            bp.ComponentsArray = list.ToArray();
        }

        /// Shallow copy of a component from another blueprint, re-owned by `bp`.
        public static T CopyComponent<T>(BlueprintScriptableObject from, BlueprintScriptableObject to) where T : BlueprintComponent
        {
            var src = from.ComponentsArray.OfType<T>().FirstOrDefault();
            if (src == null) throw new Exception($"{from.name} has no {typeof(T).Name}");
            var copy = (T)AccessTools.Method(typeof(object), "MemberwiseClone").Invoke(src, null);
            AddComponents(to, copy);
            return copy;
        }

        // ---- reflection for private serialized fields ----
        public static void Set(object obj, string field, object value)
        {
            var f = AccessTools.Field(obj.GetType(), field);
            if (f == null) throw new Exception($"No field {field} on {obj.GetType().Name}");
            if (f.FieldType.IsEnum && value is string s) value = Enum.Parse(f.FieldType, s);
            f.SetValue(obj, value);
        }

        public static object GetField(object obj, string field) => AccessTools.Field(obj.GetType(), field).GetValue(obj);

        public static void SetText(BlueprintUnitFact fact, string displayName, string description)
        {
            Set(fact, "m_DisplayName", Strings.Make(fact.AssetGuid + ".name", displayName));
            Set(fact, "m_Description", Strings.Make(fact.AssetGuid + ".desc", description));
        }

        public static void CopyIcon(BlueprintUnitFact to, string fromGuid)
        {
            var from = Get<BlueprintUnitFact>(fromGuid);
            Set(to, "m_Icon", (Sprite)GetField(from, "m_Icon"));
        }

        public static ActionList Actions(params GameAction[] actions) => new ActionList { Actions = actions };

        public static ConditionsChecker Conditions(params Condition[] conditions)
            => new ConditionsChecker { Conditions = conditions };
    }

    /// Mod strings, served through a LocalizationPack.GetText prefix so they survive language changes.
    internal static class Strings
    {
        static readonly Dictionary<string, string> s_Texts = new Dictionary<string, string>();

        public static LocalizedString Make(string key, string text)
        {
            key = "Gravewalker." + key;
            s_Texts[key] = text;
            return new LocalizedString { Key = key };
        }

        [HarmonyPatch(typeof(LocalizationPack), nameof(LocalizationPack.GetText))]
        static class GetText_Patch
        {
            static bool Prefix(string key, ref string __result)
            {
                if (key == null || !s_Texts.TryGetValue(key, out var text)) return true;
                __result = text;
                return false;
            }
        }
    }
}
```

#### src/Components.cs
```csharp
using System.Linq;
using HarmonyLib;
using Kingmaker;
using Kingmaker.Blueprints;
using Kingmaker.Blueprints.Classes;
using Kingmaker.Designers.Mechanics.Facts;
using Kingmaker.EntitySystem.Entities;
using Kingmaker.UnitLogic;
using Kingmaker.UnitLogic.Abilities;
using Kingmaker.UnitLogic.Abilities.Blueprints;
using Kingmaker.UnitLogic.Abilities.Components.Base;
using Kingmaker.UnitLogic.Buffs.Blueprints;
using Kingmaker.Utility;

namespace Gravewalker
{
    /// Bonethrall: total HD of undead the witch holds with Bonethrall can't exceed her caster level
    /// (witch level). Counts units carrying either Bonethrall buff cast by this caster.
    internal class BonethrallHitDiceLimit : BlueprintComponent, IAbilityTargetRestriction
    {
        public BlueprintBuffReference[] Buffs;
        public BlueprintCharacterClassReference Class;

        static int HD(UnitEntityData u) => u.Descriptor.Progression.CharacterLevel;

        int Used(UnitEntityData caster)
        {
            int sum = 0;
            foreach (var u in Game.Instance.State.Units)
            {
                if (u == null || u == caster || u.Descriptor.State.IsDead) continue;
                if (Buffs.Any(b => u.Buffs.Enumerable.Any(x => x.Blueprint == b.Get() && x.Context?.MaybeCaster == caster)))
                    sum += HD(u);
            }
            return sum;
        }

        int Limit(UnitEntityData caster) => caster.Descriptor.Progression.GetClassLevel(Class.Get());

        public bool IsTargetRestrictionPassed(UnitEntityData caster, TargetWrapper target)
        {
            var unit = target.Unit;
            if (unit == null) return false;
            return Used(caster) + HD(unit) <= Limit(caster);
        }

        public string GetAbilityTargetRestrictionUIText(UnitEntityData caster, TargetWrapper target)
            => $"Bonethrall limit: {Used(caster)} + {HD(target.Unit)} HD exceeds {Limit(caster)}";
    }

    /// Possess Undead: lets the player directly control a Bonethralled undead.
    /// ChangeFaction (from the Bonethrall buff) holds PreventDirectControl; this releases it while active.
    internal class GrantDirectControl : UnitFactComponentDelegate
    {
        protected override void OnTurnOn()
        {
            if (Owner.PreventDirectControl) Owner.PreventDirectControl.Release();
            Owner.Commands.InterruptAll(true);
        }

        protected override void OnTurnOff()
        {
            // Only take control back while Bonethrall still holds the unit (it retained the flag itself).
            if (Owner.Buffs.Enumerable.Any(b => GravewalkerArchetype.IsBonethrallBuff(b.Blueprint)))
                Owner.PreventDirectControl.Retain();
            Owner.Commands.InterruptAll(true);
        }
    }

    /// Deliver Touch Spells: the toggle's AutoMetamagic(Reach) only applies to witch touch spells.
    [HarmonyPatch(typeof(AutoMetamagic), nameof(AutoMetamagic.ShouldApplyTo))]
    static class AutoMetamagic_ShouldApplyTo_Patch
    {
        static void Postfix(AutoMetamagic c, BlueprintAbility ability, AbilityData data, ref bool __result)
        {
            if (!__result || c.OwnerBlueprint == null || c.OwnerBlueprint.AssetGuid != GravewalkerArchetype.DeliverTouchBuffGuid)
                return;
            if (ability.Range != AbilityRange.Touch) { __result = false; return; }
            var book = data?.Spellbook?.Blueprint;
            if (book != null && book != GravewalkerArchetype.WitchSpellbook) __result = false;
        }
    }
}
```

#### src/Gravewalker.cs
```csharp
// Gravewalker witch archetype (Pathfinder RPG Ultimate Magic), adapted to WotR.
// Reference archetype in the base game: HexChannelerWitchArchetype (191b4be2152fde541ac8984c7f36e91d).
using System.Collections.Generic;
using System.Linq;
using Kingmaker.Blueprints;
using Kingmaker.Blueprints.Classes;
using Kingmaker.Blueprints.Classes.Spells;
using Kingmaker.Blueprints.Facts;
using Kingmaker.Designers.EventConditionActionSystem.Actions;
using Kingmaker.Designers.Mechanics.Facts;
using Kingmaker.ElementsSystem;
using Kingmaker.EntitySystem.Stats;
using Kingmaker.Enums;
using Kingmaker.RuleSystem;
using Kingmaker.UnitLogic;
using Kingmaker.UnitLogic.Abilities;
using Kingmaker.UnitLogic.Abilities.Blueprints;
using Kingmaker.UnitLogic.Abilities.Components;
using Kingmaker.UnitLogic.Abilities.Components.AreaEffects;
using Kingmaker.UnitLogic.Abilities.Components.TargetCheckers;
using Kingmaker.UnitLogic.ActivatableAbilities;
using Kingmaker.UnitLogic.Buffs.Blueprints;
using Kingmaker.UnitLogic.Buffs.Components;
using Kingmaker.UnitLogic.FactLogic;
using Kingmaker.UnitLogic.Mechanics;
using Kingmaker.UnitLogic.Mechanics.Actions;
using Kingmaker.UnitLogic.Mechanics.Components;
using Kingmaker.UnitLogic.Mechanics.Conditions;
using Kingmaker.Utility;

namespace Gravewalker
{
    internal static class GravewalkerArchetype
    {
        // ---- vanilla blueprints ----
        const string WitchClass = "1b9873f1e7bfe5449bc84d03e9c8e3cc";
        const string WitchHexSelection = "9846043cf51251a4897728ed6e24e76f";
        const string WitchFamiliarSelection = "29a333b7ccad3214ea3a51943fa0d8e9";
        const string CommandUndead = "0b101dd5618591e478f825f0eef155b4";
        const string CommandUndeadBuff = "7cd727ddd4cc4be498720e45f0c1f6f4";
        const string AnimateDead = "4b76d32feb089ad4499c3a1ce8e1ac27";
        const string CreateUndead = "76a11b460be25e44ca85904d6806e5a3";
        const string CreateGreaterUndead = "8ba9b6e4df4c46a597154e2b8e7e6e4a";
        const string UndeadType = "734a29b693e9ec346ba2951b27987e33";
        const string MisfortuneHexAbility = "46cf5c995494e784c8d9a1696f9c61a7"; // source of hex DC / CL params
        const string UnholyAura = "47f9cb1c367a5e4489cfa32fce290f86";
        const string DominatePerson = "d7cbd2004ce66a042aeab2e95a3c5c61";

        // ---- new blueprints (fixed GUIDs: saves reference these) ----
        const string ArchetypeGuid = "7949a01c43ed4986897f0f30ffb851f9";
        const string SpellPoppetGuid = "9448d1fdb9034907935224e6140ba48d";
        const string DeliverTouchFeatureGuid = "b377f7e4ce92457a9c707069d155b8df";
        const string DeliverTouchToggleGuid = "208810192c124145a172949f068a89e8";
        const string DeliverTouchBuffGuidStr = "c1ef339492fb43d7a63fc143fc1df02e";
        const string AuraEffectBuffGuid = "cdc9c5430e2a4e2fac2abe1385814ea3";
        const string BonethrallFeatureGuid = "f352b25214f145aa995c13965d091845";
        const string BonethrallAbilityGuid = "2ece76b7fda74bddb10b06a678525537";
        const string BonethrallBuffGuid = "79492a708fe24a4c91404a4d7b68eaa6";
        const string BonethrallIntelligentBuffGuid = "d1e9cce5727348afb13d7e3bf23a8c21";
        const string PossessFeatureGuid = "f4f7fefdb7ed4f4f863d7bbf3c74db2f";
        const string PossessAbilityGuid = "f35af547e550450f83a4a1d3ce773850";
        const string PossessedBuffGuid = "2fe768994d92462ca9d88d657a3f3244";
        const string PossessingBuffGuid = "636d2dcfafe444c88981fbbc2f7268cf";
        const string EndPossessionAbilityGuid = "af14350bf50a48c19be8296177fd16ee";
        const string ControlUndeadGuid = "92128dab523a422199e36af61900feae";
        // Aura tiers: base GUID with the last two hex digits replaced by the tier index.
        const string AuraFeatureBase = "9bcb06831a5f496a8b29fecbac46e3";
        const string AuraBuffBase = "ac18583f04294670b525472eb994c2";
        const string AuraAreaBase = "dae63d8e414b4ed788bdfee0e04021";

        static readonly (int level, string guid, string spell, int spellLevel)[] PatronSpells =
        {
            (4, "ef79f35a255148c8951fe49d4315a6e8", CommandUndead, 2),
            (6, "92291e25221b4ea29b925eee5fe73670", AnimateDead, 3),
            (12, "00b9170731c44980bb935748621d2f9b", CreateUndead, 6),
            (14, "23b189bd55214b5597699401e8943006", ControlUndeadGuid, 7),
            (16, "a3d4715d79a842b296000898ec63c886", CreateGreaterUndead, 8),
        };

        internal static readonly BlueprintGuid DeliverTouchBuffGuid = BlueprintGuid.Parse(DeliverTouchBuffGuidStr);
        internal static BlueprintSpellbook WitchSpellbook;
        static BlueprintBuff s_BonethrallBuff, s_BonethrallIntelligentBuff;

        internal static bool IsBonethrallBuff(BlueprintBuff bp) => bp == s_BonethrallBuff || bp == s_BonethrallIntelligentBuff;

        public static void Build()
        {
            var witch = Bp.Get<BlueprintCharacterClass>(WitchClass);
            WitchSpellbook = witch.Spellbook;

            var add = new Dictionary<int, List<BlueprintFeatureBase>>();
            void At(int level, BlueprintFeatureBase f)
            {
                if (!add.TryGetValue(level, out var l)) add[level] = l = new List<BlueprintFeatureBase>();
                l.Add(f);
            }

            At(1, BuildSpellPoppet());
            foreach (var (level, feature) in BuildAura()) At(level, feature);
            At(3, BuildDeliverTouch());
            At(4, BuildBonethrall(witch));
            At(8, BuildPossessUndead());
            BuildControlUndead();
            foreach (var (level, feature) in BuildPatronSpells()) At(level, feature);

            var arch = Bp.Create<BlueprintArchetype>("GravewalkerWitchArchetype", ArchetypeGuid);
            arch.LocalizedName = Strings.Make("archetype.name", "Gravewalker");
            arch.LocalizedDescription = Strings.Make("archetype.desc",
                "Gravewalkers are witches who are obsessed with the occult and the manipulation of the dead, especially mindless undead. "
                + "Instead of a familiar she carries a spell poppet, she is surrounded by an aura of desecration, and she can seize control of undead within it.");
            arch.LocalizedDescriptionShort = Strings.Make("archetype.short", "A witch who binds and possesses the undead.");
            arch.AddFeatures = add.OrderBy(kv => kv.Key).Select(kv => Entry(kv.Key, kv.Value.ToArray())).ToArray();
            var hex = Bp.Get<BlueprintFeatureBase>(WitchHexSelection);
            arch.RemoveFeatures = new[]
            {
                Entry(1, hex, Bp.Get<BlueprintFeatureBase>(WitchFamiliarSelection)),
                Entry(4, hex),
                Entry(8, hex),
            };

            var archetypes = (BlueprintArchetypeReference[])Bp.GetField(witch, "m_Archetypes");
            Bp.Set(witch, "m_Archetypes", archetypes.Append(Bp.Ref<BlueprintArchetypeReference>(arch)).ToArray());
        }

        static LevelEntry Entry(int level, params BlueprintFeatureBase[] features)
        {
            var e = new LevelEntry { Level = level };
            e.SetFeatures(features);
            return e;
        }

        static BlueprintFeature Feature(string name, string guid, string displayName, string description, string iconFrom)
        {
            var f = Bp.Create<BlueprintFeature>(name, guid);
            f.IsClassFeature = true;
            Bp.SetText(f, displayName, description);
            if (iconFrom != null) Bp.CopyIcon(f, iconFrom);
            return f;
        }

        static BlueprintBuff Buff(string name, string guid, string displayName, string description, string iconFrom, bool hidden = false)
        {
            var b = Bp.Create<BlueprintBuff>(name, guid);
            Bp.SetText(b, displayName, description);
            if (iconFrom != null) Bp.CopyIcon(b, iconFrom);
            if (hidden) Bp.Set(b, "m_Flags", "HiddenInUi");
            b.Stacking = StackingType.Replace;
            b.FxOnStart = new Kingmaker.ResourceLinks.PrefabLink();
            b.FxOnRemove = new Kingmaker.ResourceLinks.PrefabLink();
            return b;
        }

        static AbilityTargetHasFact HasFact(bool inverted, bool fromCaster, params SimpleBlueprint[] facts)
        {
            var c = new AbilityTargetHasFact { Inverted = inverted, FromCaster = fromCaster };
            Bp.Set(c, "m_CheckedFacts", facts.Select(f => Bp.Ref<BlueprintUnitFactReference>(f)).ToArray());
            return c;
        }

        static ContextActionApplyBuff ApplyBuff(BlueprintBuff buff, ContextDurationValue duration, bool toCaster = false)
        {
            var a = new ContextActionApplyBuff
            {
                Permanent = duration == null,
                DurationValue = duration ?? new ContextDurationValue { DiceCountValue = 0, BonusValue = 0 },
                ToCaster = toCaster,
                AsChild = false,
                IsNotDispelable = true,
            };
            Bp.Set(a, "m_Buff", Bp.Ref<BlueprintBuffReference>(buff));
            return a;
        }

        static ContextActionRemoveBuff RemoveBuff(BlueprintBuff buff, bool toCaster)
        {
            var a = new ContextActionRemoveBuff { ToCaster = toCaster };
            Bp.Set(a, "m_Buff", Bp.Ref<BlueprintBuffReference>(buff));
            return a;
        }

        static ContextDurationValue PerLevel(DurationRate rate) => new ContextDurationValue
        {
            Rate = rate,
            DiceType = DiceType.Zero,
            DiceCountValue = 0,
            BonusValue = new ContextValue { ValueType = ContextValueType.Rank },
        };

        // ---------------- Spell Poppet ----------------
        static BlueprintFeature BuildSpellPoppet() => Feature("GravewalkerSpellPoppet", SpellPoppetGuid, "Spell Poppet",
            "A gravewalker does not have a familiar. Instead she keeps her spells in a poppet, an inanimate doll made of human skin "
            + "and stuffed with bone shards, fingernails, and grave dirt. It works like a familiar for the purpose of storing her spells.\n"
            + "This ability replaces the witch's familiar.",
            WitchFamiliarSelection);

        // ---------------- Aura of Desecration ----------------
        static IEnumerable<(int, BlueprintFeature)> BuildAura()
        {
            var effect = Buff("GravewalkerAuraOfDesecrationEffect", AuraEffectBuffGuid, "Aura of Desecration",
                "This creature is within a gravewalker's aura of desecration: channeled negative energy it creates has its DC increased by 1, "
                + "and it gains a +1 profane bonus on saving throws against channeled positive energy.", UnholyAura);
            var dc = new IncreaseSpellDescriptorDC { Descriptor = SpellDescriptor.ChannelNegativeHarm, BonusDC = 1, ModifierDescriptor = ModifierDescriptor.Profane };
            var save = new SavingThrowBonusAgainstDescriptor
            {
                SpellDescriptor = SpellDescriptor.ChannelPositiveHarm,
                ModifierDescriptor = ModifierDescriptor.Profane,
                Value = 1,
                Bonus = 0,
            };
            Bp.AddComponents(effect, dc, save);

            BlueprintFeature prev = null;
            for (int i = 0; i <= 10; i++)
            {
                int feet = 20 + 5 * i;
                int level = i == 0 ? 1 : i == 10 ? 20 : 1 + 2 * i;
                string suffix = i.ToString("x2");

                var area = Bp.Create<BlueprintAbilityAreaEffect>($"GravewalkerAuraOfDesecrationArea{feet}", AuraAreaBase + suffix);
                area.Shape = AreaEffectShape.Cylinder;
                area.Size = new Feet(feet);
                area.AffectEnemies = true;
                area.AggroEnemies = false;
                area.Fx = new Kingmaker.ResourceLinks.PrefabLink();
                var areaBuff = new AbilityAreaEffectBuff { Condition = Bp.Conditions() };
                Bp.Set(areaBuff, "m_Buff", Bp.Ref<BlueprintBuffReference>(effect));
                Bp.AddComponents(area, areaBuff);

                var auraBuff = Buff($"GravewalkerAuraOfDesecrationBuff{feet}", AuraBuffBase + suffix, "Aura of Desecration",
                    $"The gravewalker radiates a {feet}-foot aura of desecration.", UnholyAura);
                var addArea = new AddAreaEffect();
                Bp.Set(addArea, "m_AreaEffect", Bp.Ref<BlueprintAbilityAreaEffectReference>(area));
                Bp.AddComponents(auraBuff, addArea);

                var feature = Feature($"GravewalkerAuraOfDesecration{feet}", AuraFeatureBase + suffix, $"Aura of Desecration ({feet} ft.)",
                    "At 1st level, a gravewalker is surrounded by a 20-foot-radius aura of desecration. Within it, channeled negative energy "
                    + "has its DC increased by 1 and undead gain a +1 profane bonus on saves against channeled positive energy "
                    + "(this stands in for the tabletop +1 turn resistance, which the game doesn't have). "
                    + "The radius increases by 5 feet at 3rd level and every 2 levels thereafter, to a maximum of 70 feet at 20th level.\n"
                    + "This ability replaces the witch's 1st-level hex.", UnholyAura);
                var aura = new AuraFeatureComponent();
                Bp.Set(aura, "m_Buff", Bp.Ref<BlueprintBuffReference>(auraBuff));
                Bp.AddComponents(feature, aura);
                if (prev != null)
                {
                    var remove = new RemoveFeatureOnApply();
                    Bp.Set(remove, "m_Feature", Bp.Ref<BlueprintUnitFactReference>(prev));
                    Bp.AddComponents(feature, remove);
                }
                prev = feature;
                yield return (level, feature);
            }
        }

        static BlueprintBuff AuraEffect => Bp.Get<BlueprintBuff>(AuraEffectBuffGuid);

        // ---------------- Deliver Touch Spells ----------------
        static BlueprintFeature BuildDeliverTouch()
        {
            var buff = Buff("GravewalkerDeliverTouchSpellsBuff", DeliverTouchBuffGuidStr, "Deliver Touch Spells",
                "Witch touch spells are delivered at range through the spell poppet.", CommandUndead);
            var meta = new AutoMetamagic { Metamagic = Metamagic.Reach, Abilities = new List<BlueprintAbilityReference>() };
            Bp.Set(meta, "m_AllowedAbilities", "SpellOnly");
            Bp.Set(meta, "m_IncludeClasses", new BlueprintCharacterClassReference[0]);
            Bp.Set(meta, "m_ExcludeClasses", new BlueprintCharacterClassReference[0]);
            Bp.AddComponents(buff, meta);

            var toggle = Bp.Create<BlueprintActivatableAbility>("GravewalkerDeliverTouchSpellsToggle", DeliverTouchToggleGuid);
            Bp.SetText(toggle, "Deliver Touch Spells",
                "While active, the gravewalker's witch touch spells are cast as if with the Reach Spell metamagic, delivered by stabbing a pin into her poppet.");
            Bp.CopyIcon(toggle, CommandUndead);
            Bp.Set(toggle, "m_Buff", Bp.Ref<BlueprintBuffReference>(buff));
            toggle.DeactivateImmediately = true;
            toggle.DoNotTurnOffOnRest = true;

            var feature = Feature("GravewalkerDeliverTouchSpells", DeliverTouchFeatureGuid, "Deliver Touch Spells",
                "At 3rd level, after casting a touch spell, a gravewalker can stab a pin into her poppet to deliver the spell as a ranged touch attack.\n"
                + "In this game: a toggle that applies Reach Spell to the gravewalker's witch touch spells at no cost.",
                CommandUndead);
            Bp.AddComponents(feature, AddFacts(toggle));
            return feature;
        }

        static AddFacts AddFacts(params BlueprintUnitFact[] facts)
        {
            var c = new AddFacts();
            Bp.Set(c, "m_Facts", facts.Select(f => Bp.Ref<BlueprintUnitFactReference>(f)).ToArray());
            return c;
        }

        // ---------------- Bonethrall ----------------
        static BlueprintFeature BuildBonethrall(BlueprintCharacterClass witch)
        {
            var commandBuff = Bp.Get<BlueprintBuff>(CommandUndeadBuff);
            var possessed = Buff("GravewalkerPossessedBuff", PossessedBuffGuid, "Possessed",
                "This undead creature is directly controlled by a gravewalker.", DominatePerson);

            BlueprintBuff ThrallBuff(string name, string guid, string desc)
            {
                var b = Buff(name, guid, "Bonethrall", desc, CommandUndead);
                // End any possession first, so the direct-control flag is restored before the faction reverts.
                Bp.AddComponents(b, new AddFactContextActions
                {
                    Activated = Bp.Actions(),
                    Deactivated = Bp.Actions(RemoveBuff(possessed, false)),
                    NewRound = Bp.Actions(),
                    Dispose = Bp.Actions(),
                });
                Bp.CopyComponent<ChangeFaction>(commandBuff, b);
                return b;
            }
            s_BonethrallBuff = ThrallBuff("GravewalkerBonethrallBuff", BonethrallBuffGuid,
                "This undead creature is controlled by a gravewalker.");
            s_BonethrallIntelligentBuff = ThrallBuff("GravewalkerBonethrallIntelligentBuff", BonethrallIntelligentBuffGuid,
                "This intelligent undead creature is controlled by a gravewalker until it can attempt a new save tomorrow.");

            var ability = Bp.Create<BlueprintAbility>("GravewalkerBonethrallAbility", BonethrallAbilityGuid);
            Bp.SetText(ability, "Bonethrall",
                "The gravewalker forces her will on an undead creature within her aura of desecration. On a failed Will save (hex DC) "
                + "it is controlled as if by command undead, even if it later leaves the aura. Intelligent undead get a new save each day. "
                + "She can control up to 1 HD of undead per witch level.");
            Bp.CopyIcon(ability, CommandUndead);
            ability.Type = AbilityType.Supernatural;
            ability.Range = AbilityRange.Custom;
            ability.CustomRange = new Feet(70);
            ability.CanTargetEnemies = true;
            ability.CanTargetFriends = true;
            ability.CanTargetSelf = false;
            ability.EffectOnEnemy = AbilityEffectOnUnit.Harmful;
            ability.EffectOnAlly = AbilityEffectOnUnit.Harmful;
            ability.ActionType = Kingmaker.UnitLogic.Commands.Base.UnitCommand.CommandType.Standard;
            ability.LocalizedDuration = Strings.Make("bonethrall.duration", "Permanent (intelligent undead: 1 day)");
            ability.LocalizedSavingThrow = Strings.Make("bonethrall.save", "Will negates");
            ability.AvailableMetamagic = 0;

            var intelligent = new Conditional
            {
                ConditionsChecker = Bp.Conditions(new ContextConditionStatValue { Stat = StatType.Intelligence, N = 1 }),
                IfTrue = Bp.Actions(ApplyBuff(s_BonethrallIntelligentBuff, new ContextDurationValue { Rate = DurationRate.Days, DiceCountValue = 0, BonusValue = 1 })),
                IfFalse = Bp.Actions(ApplyBuff(s_BonethrallBuff, null)),
            };
            Bp.AddComponents(ability,
                HasFact(false, false, Bp.Get<BlueprintUnitFact>(UndeadType)),
                HasFact(false, true, AuraEffect),
                HasFact(true, false, s_BonethrallBuff, s_BonethrallIntelligentBuff),
                new BonethrallHitDiceLimit
                {
                    Buffs = new[] { Bp.Ref<BlueprintBuffReference>(s_BonethrallBuff), Bp.Ref<BlueprintBuffReference>(s_BonethrallIntelligentBuff) },
                    Class = Bp.Ref<BlueprintCharacterClassReference>(witch),
                },
                new AbilityEffectRunAction
                {
                    SavingThrowType = SavingThrowType.Will,
                    Actions = Bp.Actions(new ContextActionConditionalSaved { Succeed = Bp.Actions(), Failed = Bp.Actions(intelligent) }),
                });
            Bp.CopyComponent<ContextSetAbilityParams>(Bp.Get<BlueprintAbility>(MisfortuneHexAbility), ability);

            var feature = Feature("GravewalkerBonethrall", BonethrallFeatureGuid, "Bonethrall",
                "At 4th level, a gravewalker can take control of an undead creature within her aura of desecration by forcing her will upon it "
                + "(Will negates, hex DC). A failed save means the undead is controlled as if by command undead, even outside the aura. "
                + "Intelligent undead receive a new saving throw each day. She can control up to 1 HD of undead per caster level.\n"
                + "This ability replaces the hex gained at 4th level.", CommandUndead);
            Bp.AddComponents(feature, AddFacts(ability));
            return feature;
        }

        // ---------------- Possess Undead ----------------
        static BlueprintFeature BuildPossessUndead()
        {
            var possessed = Bp.Get<BlueprintBuff>(PossessedBuffGuid);
            var possessing = Buff("GravewalkerPossessingBuff", PossessingBuffGuid, "Possessing Undead",
                "The gravewalker's soul is in her poppet, controlling one of her undead minions. Her body cannot act or move.", DominatePerson);
            Bp.AddComponents(possessing,
                new AddCondition { Condition = UnitCondition.CantAct },
                new AddCondition { Condition = UnitCondition.CantMove });

            var end = Bp.Create<BlueprintAbility>("GravewalkerEndPossessionAbility", EndPossessionAbilityGuid);
            Bp.SetText(end, "End Possession", "The gravewalker's soul returns from this undead creature to her body.");
            Bp.CopyIcon(end, DominatePerson);
            end.Type = AbilityType.Special;
            end.Range = AbilityRange.Personal;
            end.CanTargetSelf = true;
            end.ActionType = Kingmaker.UnitLogic.Commands.Base.UnitCommand.CommandType.Free;
            end.LocalizedDuration = Strings.Make("endpossess.duration", "");
            end.LocalizedSavingThrow = Strings.Make("endpossess.save", "");
            Bp.AddComponents(end, new AbilityEffectRunAction { Actions = Bp.Actions(RemoveBuff(possessed, false)) });

            Bp.AddComponents(possessed,
                new GrantDirectControl(),
                AddFacts(end),
                new AddFactContextActions
                {
                    Activated = Bp.Actions(),
                    Deactivated = Bp.Actions(RemoveBuff(possessing, true)),
                    NewRound = Bp.Actions(),
                    Dispose = Bp.Actions(),
                });

            var ability = Bp.Create<BlueprintAbility>("GravewalkerPossessUndeadAbility", PossessAbilityGuid);
            Bp.SetText(ability, "Possess Undead",
                "The gravewalker takes direct control of one of her bonethralls within her aura of desecration, as if using magic jar "
                + "with her poppet as the receptacle. The minion gets no save. Lasts 1 minute per witch level; her body cannot act meanwhile.");
            Bp.CopyIcon(ability, DominatePerson);
            ability.Type = AbilityType.SpellLike;
            ability.Range = AbilityRange.Custom;
            ability.CustomRange = new Feet(70);
            ability.CanTargetFriends = true;
            ability.CanTargetEnemies = false;
            ability.CanTargetSelf = false;
            ability.EffectOnAlly = AbilityEffectOnUnit.Helpful;
            ability.ActionType = Kingmaker.UnitLogic.Commands.Base.UnitCommand.CommandType.Standard;
            ability.LocalizedDuration = Strings.Make("possess.duration", "1 minute/level");
            ability.LocalizedSavingThrow = Strings.Make("possess.save", "None");
            var duration = PerLevel(DurationRate.Minutes);
            Bp.AddComponents(ability,
                HasFact(false, true, s_BonethrallBuff, s_BonethrallIntelligentBuff),
                HasFact(false, true, AuraEffect),
                HasFact(true, false, possessed),
                new AbilityEffectRunAction
                {
                    Actions = Bp.Actions(ApplyBuff(possessed, duration), ApplyBuff(possessing, PerLevel(DurationRate.Minutes), toCaster: true)),
                },
                new ContextRankConfig());
            Bp.CopyComponent<ContextSetAbilityParams>(Bp.Get<BlueprintAbility>(MisfortuneHexAbility), ability);

            var feature = Feature("GravewalkerPossessUndead", PossessFeatureGuid, "Possess Undead",
                "At 8th level, a gravewalker can take direct control of one of her undead minions within her aura of desecration, "
                + "as if casting magic jar with her poppet as the receptacle. The minion gets no saving throw.\n"
                + "In this game: you directly control one of your bonethralls for 1 minute per witch level while your body cannot act. "
                + "Use End Possession on the minion to return early.\n"
                + "This ability replaces the hex gained at 8th level.", DominatePerson);
            Bp.AddComponents(feature, AddFacts(ability));
            return feature;
        }

        // ---------------- Control Undead (not in the base game) ----------------
        static void BuildControlUndead()
        {
            var spell = Bp.Create<BlueprintAbility>("GravewalkerControlUndead", ControlUndeadGuid);
            Bp.SetText(spell, "Control Undead",
                "This spell enables you to control an undead creature for a short period of time. The subject must succeed on a Will save "
                + "or be commanded as an ally for 1 minute per caster level. Intelligent undead remember that you controlled them.\n"
                + "In this game: affects a single undead target.");
            Bp.CopyIcon(spell, CommandUndead);
            spell.Type = AbilityType.Spell;
            spell.Range = AbilityRange.Close;
            spell.CanTargetEnemies = true;
            spell.CanTargetFriends = true;
            spell.CanTargetSelf = false;
            spell.SpellResistance = true;
            spell.EffectOnEnemy = AbilityEffectOnUnit.Harmful;
            spell.EffectOnAlly = AbilityEffectOnUnit.Harmful;
            spell.ActionType = Kingmaker.UnitLogic.Commands.Base.UnitCommand.CommandType.Standard;
            spell.AvailableMetamagic = Metamagic.Extend | Metamagic.Heighten | Metamagic.Quicken | Metamagic.Reach | Metamagic.CompletelyNormal;
            spell.LocalizedDuration = Strings.Make("controlundead.duration", "1 minute/level");
            spell.LocalizedSavingThrow = Strings.Make("controlundead.save", "Will negates");
            Bp.AddComponents(spell,
                new SpellComponent { School = SpellSchool.Necromancy },
                HasFact(false, false, Bp.Get<BlueprintUnitFact>(UndeadType)),
                new AbilityEffectRunAction
                {
                    SavingThrowType = SavingThrowType.Will,
                    Actions = Bp.Actions(new ContextActionConditionalSaved
                    {
                        Succeed = Bp.Actions(),
                        Failed = Bp.Actions(SpellBuff(Bp.Get<BlueprintBuff>(CommandUndeadBuff), PerLevel(DurationRate.Minutes))),
                    }),
                },
                new ContextRankConfig());
        }

        static ContextActionApplyBuff SpellBuff(BlueprintBuff buff, ContextDurationValue duration)
        {
            var a = ApplyBuff(buff, duration);
            a.IsFromSpell = true;
            a.IsNotDispelable = false;
            return a;
        }

        // ---------------- Patron spells ----------------
        static IEnumerable<(int, BlueprintFeature)> BuildPatronSpells()
        {
            foreach (var (level, guid, spellGuid, spellLevel) in PatronSpells)
            {
                var spell = Bp.Get<BlueprintAbility>(spellGuid);
                var f = Feature($"GravewalkerSpell{level}", guid, "Gravewalker Spell: " + spell.Name,
                    $"At {level}th level, a gravewalker adds {spell.Name} to her spellbook as a {spellLevel}th-level witch spell.", null);
                Bp.Set(f, "m_Icon", Bp.GetField(spell, "m_Icon"));
                var known = new AddKnownSpell { SpellLevel = spellLevel };
                Bp.Set(known, "m_CharacterClass", Bp.Ref<BlueprintCharacterClassReference>(WitchClass));
                Bp.Set(known, "m_Spell", Bp.Ref<BlueprintAbilityReference>(spell));
                Bp.AddComponents(f, known);
                yield return (level, f);
            }
        }
    }
}
```

---

Related: [[Custom Race Head - Creation Guide]], [[Human Female Head - Code & Asset Exploration]]
