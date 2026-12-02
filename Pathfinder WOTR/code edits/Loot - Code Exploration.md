# Loot - Code Exploration

Map of decompiled code (`exported/decomp/Assembly-CSharp`) involving loot: enemy drops, chests, quest/scripted rewards, random encounters, crusade, dungeon, vendors.
All paths below are relative to `Assembly-CSharp/Kingmaker/`.

> [!note] Quests have no reward fields
> Nothing in `Blueprints/Quests` or `AreaLogic/QuestSystem` mentions rewards, loot or items. Quest rewards are given by designer actions run from dialogs, etudes and triggers (see [[#4. Quest and scripted rewards]]).

## Where to start
- **Enemy drops:** `UnitLogic/FactLogic/AddLoot.cs` + `BlueprintUnitLoot` and its pack variants
- **Chests:** `View/MapObjects/InteractionLootPart.cs`
- **Random-encounter chests:** `RandomEncounters/CombatRandomEncountersGenerator.cs`

## 1. Core loot data (`Blueprints/Loot/`)
- `BlueprintLoot.cs` — a loot table
- `BlueprintUnitLoot.cs` — base for enemy loot; variants:
  - `LootItemsPackFixed.cs`
  - `LootItemsPackFixedAndNotInPlayerInitialInventory.cs`
  - `LootItemsPackVariable.cs`
- Entries & item types: `LootEntry.cs`, `LootItem.cs`, `LootItemAndWeight.cs`, `LootRandomItem.cs`, `LootItemType.cs`, `LootType.cs`, `BlueprintLootComponent.cs`
- Random "trash" loot: `RandomTrashLootConfig.cs`, `TrashLootSettings.cs`, `Enums/TrashLootType.cs`, `Enums/LootSetting.cs`
- Reference wrappers (`Blueprints/`): `BlueprintLootReference.cs`, `BlueprintUnitLootReference.cs`, `TrashLootSettingsReference.cs`, `BlueprintGenericPackLootReference.cs`
- `Blueprints/Items/BlueprintItem.cs` — item-level loot flags

## 2. Enemy loot
- **`UnitLogic/FactLogic/AddLoot.cs`** — adds loot to a unit's inventory on spawn (main entry point for enemy drops)
- **`EntitySystem/Entities/UnitEntityData.cs`**
  - `DropLootToGround()` — line ~1792
  - `TransferInventoryToDroppedLoot()` — line ~2429
  - `HasLoot` (~481), `IsDeadAndHasLoot` (~1043) — decide whether a corpse has loot
- `UnitLogic/FactLogic/DropLootAndDestroyOnDeactivate.cs` — drops loot when unit is deactivated/destroyed
- `UnitLogic/Commands/UnitLootUnit.cs` — command for looting a corpse
- `Items/ItemEntity.cs` — per-item `IsLootable`, `NeedSkinningForCollect`
- `Visual/HitSystem/HitSystemRoot.cs` — bag used on dismemberment (`GetDismemberLoot`)

## 3. Chests, containers, dropped bags (`View/MapObjects/`)
- **`InteractionLootPart.cs`** — a container's contents
- `InteractionLoot.cs`, `InteractionLootSettings.cs` — the interaction itself
- `LootContainerType.cs` — container types
- `DroppedLoot.cs` — bag on the ground; created in `UnitEntityData.cs` and in `Items/ItemsCollection.cs:~888` (player drops items)
- `View/Spawners/SpawnerLootSettings.cs` — loot settings on spawners
- `UnitLogic/Mechanics/Actions/ClearChestsLootAction.cs` — empties chests
- `Controllers/MapObjects/PartyPerceptionController.cs`, `Controllers/Clicks/Handlers/ClickMapObjectHandler.cs` — finding / clicking loot objects

## 4. Quest and scripted rewards
In `Designers/EventConditionActionSystem/`:
- Actions
  - Items: `AddItemToPlayer.cs`, `AddItemsToCollection.cs`, `RemoveItemsFromCollection.cs`
  - Experience: `GainExp.cs`
  - Other: `UnlockCookingRecipe.cs`, `AddPremiumReward.cs`, `ContextActionAddRandomTrashItem.cs`, `OpenLootContainer.cs`
- Conditions / evaluators: `Conditions/IsLootEmpty.cs`, `Evaluators/LootCount.cs`, `Evaluators/MapObjectLoot.cs`, `Evaluators/Items/FirstItemFromLootEvaluator.cs`

Elsewhere:
- `Player.cs` — `GainMoney()` (~line 964) gives gold
- DLC rewards: `DLC/BlueprintDlcReward.cs`, `DLC/BlueprintDlcRewardCampaign.cs`; used/claimed tracked in `Player.cs` (~line 1931)

## 5. Random encounters (`RandomEncounters/`)
- **`CombatRandomEncountersGenerator.cs:~365`** — generates chest loot from trash-loot settings + CR
- `RandomEncounterInitializer.cs:~115` — puts that loot into chests
- Related: `RandomCombatChestData.cs`, `Settings/RandomEncountersRoot.cs`, `Settings/ChestPlaceholdersRootView.cs`
- Vendor encounters: `Settings/VendorEncounter.cs`, `Settings/VendorTable.cs`, `Settings/REVendor*.cs`

## 6. Crusade and kingdom
- `Globalmap/Blueprints/BlueprintGlobalMapPoint.cs` — `HasLoot` / `Loot` fields (~391) = loot for an army battle at that point; `LootString()` builds the tooltip
- `UI/MVVM/_VM/Crusade/CombatResult/CombatResultVM.cs` — shows that loot after the battle
- `Kingdom/Actions/`: `KingdomActionGiveLoot.cs`, `KingdomActionCollectLoot.cs`, `KingdomActionGetPartyGoldByUnitsCount.cs`
- `View/MapObjects/KingdomLootComponent.cs`, `KingdomLootPart.cs` — kingdom loot on map objects

## 7. Dungeon (`Dungeon/`)
- Loot blueprints (`Blueprints/`)
  - Tables: `BlueprintDungeonLoot.cs`, `BlueprintDungeonLootBudget.cs`, `BlueprintGenericPackLoot.cs`
  - Settings: `DungeonLootRoot.cs`, `DungeonLootSettings.cs`, `DungeonLootFilter.cs`
  - Placement: `DungeonLocatorLoot*.cs`
- Island rewards: `BlueprintDungeonIslandReward*.cs` (gold, loot, object, unit), `DungeonIslandReward*State.cs`
- `Actions/ActionGiveIslandReward.cs`, `Actions/DungeonRewardReveal.cs` — give / reveal rewards
- Boons: `Blueprints/Boons/BoonLogicGold.cs`, `BoonLogicItem.cs`
- `FactLogic/DungeonAddLootToVendor.cs` — puts loot into vendor stock
- Generation logic: `DungeonController.cs`, `Utils/DungeonUtils.cs`

## 8. Vendor stock from loot tables
- `UnitLogic/FactLogic/`: `AddLootToVendorTable.cs`, `AddVendorItems.cs`, `AddVendorItemsAction.cs`
- `UnitLogic/Parts/`: `UnitPartVendor.cs`, `SharedVendorTables.cs`
- `Blueprints/Items/BlueprintSharedVendorTable.cs`

## 9. Odd ones
- `UnitLogic/Mechanics/Actions/ContextActionBreathOfMoney.cs` — ability effect involving money
- `Cheats/CheatsItems.cs` — cheat commands for spawning items and gold

## 10. UI
- Loot window: `UI/Loot/` (`LootWindowController.cs`, `LootCollector.cs`, …), `UI/MVVM/_VM/Loot/`, `UI/MVVM/_PCView/Loot/`, `UI/MVVM/_ConsoleView/Loot/`
- Loot-all helpers: `Utility/MassLootHelper.cs`, `Utility/LootWrapper.cs`
- Local map marker: `UI/ServiceWindow/LocalMap/LocalMapMarkLoot.cs`

#pathfinder #wotr #loot

## 11. Random roll points (used by MaxLoot mod, 2026-12-01)
Project: `C:\Users\lndr\mods\pathfinder_mods\MaxLootMod` (UMM, Harmony prefixes). **Not yet tested in game.**
- `LootItemsPackVariable.AddItemsTo`: `Random.Range(m_CountFrom, m_CountTo + 1)`
- `TrashLootSettings.RandomizeLoot(setting, cost, slots, rng)`: weighted category, random item ≤ budget, extra copies vs `ChanceToIncreaseItemsCount`. Total value is always the budget (leftover = gold).
- `TrashLootSettings.RandomizeSuperTrashLoot`: `rng(1,4)` items, `rng(1,21)` gold
- `TrashLootSettings.TryGetRandomItem`: used by `ContextActionAddRandomTrashItem`
- `CombatRandomEncountersGenerator.GenerateChests`: `LootChance`, `NextRange(1, MaxChestsCount+1)`; budget split across chests
- `BlueprintDungeonLoot.GetOptionalItems`: per-item `Probability`
- `LootRandomItem`: weighted pick-one, mutually exclusive (left alone)
- `RandomTrashLootConfig.FillLootComponent`: no callers in the decomp
