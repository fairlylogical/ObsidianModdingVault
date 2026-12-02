---
tags: [wotr, loot, modding, reference]
created: 2026-12-01
source: blueprints.zip
---
# Random Loot Tables - Flattened

Every loot table in `blueprints.zip` with a `LootRandomItem` component (pick one weighted option), plus the sub-tables they use. Related: [[Loot - Code Exploration]], [[Trash Loot Reference]], MaxLoot mod (`C:/Users/lndr/mods/pathfinder_mods/MaxLootMod`).

How to read:
- `one of:` = a `LootRandomItem` roll. The % is the option's weight / total weight.
- `table X` = a nested `BlueprintUnitLoot`. Each table has its own section below; follow the link.
- `×n` = fixed count (`LootItemsPackFixed`). `×a–b` = random count (`LootItemsPackVariable`, MaxLoot gives `b`). A count on a table means that table is rolled that many times.
- Lines that aren't under a `one of:` are always added.
- **Flattened** = every distinct item the table can produce, with sub-tables fully resolved. Fanning out the pick-one rolls gives all of them.
- Names are blueprint file names. When two blueprints share a name, the heading adds the first 6 characters of the GUID.

54 pick-one tables, 28 more sub-tables they use.

## Summary

| Pick-one table | Options | Flattened items |
|---|---|---|
| [[#TrashLootAll|TrashLootAll]] | 4 | 52 |
| [[#TrashLootScrolls2|TrashLootScrolls2]] | 35 | 35 |
| [[#TrashLootScrolls3|TrashLootScrolls3]] | 33 | 33 |
| [[#TrashLootScrolls1|TrashLootScrolls1]] | 30 | 30 |
| [[#CultistsLootClericScrolls2|CultistsLootClericScrolls2]] | 25 | 25 |
| [[#TrashLootScrolls4|TrashLootScrolls4]] | 23 | 23 |
| [[#TrashLootNew1|TrashLootNew1]] | 17 | 17 |
| [[#TrashLootPotions2|TrashLootPotions2]] | 17 | 17 |
| [[#CultistsLootClericScrolls1|CultistsLootClericScrolls1]] | 17 | 17 |
| [[#CultistsLootWizardScrolls1|CultistsLootWizardScrolls1]] | 17 | 17 |
| [[#CultistsLootWizardScrolls2|CultistsLootWizardScrolls2]] | 17 | 17 |
| [[#JewelryCR8|JewelryCR8]] | 9 | 16 |
| [[#TrashLootJewerly|TrashLootJewerly]] | 15 | 15 |
| [[#FullCR8|FullCR8]] | 6 | 15 |
| [[#FullCR9|FullCR9]] | 3 | 15 |
| [[#FullVariant3CR9|FullVariant3CR9]] | 3 | 15 |
| [[#JewelryCR7|JewelryCR7]] | 8 | 14 |
| [[#TrashLootNew7|TrashLootNew7]] | 13 | 13 |
| [[#TrashLootStandardWeaponsAndArmor|TrashLootStandardWeaponsAndArmor]] | 14 | 13 |
| [[#FullCR7|FullCR7]] | 6 | 13 |
| [[#JewelryCR6|JewelryCR6]] | 8 | 13 |
| [[#TrashLootNew3|TrashLootNew3]] | 12 | 12 |
| [[#FullCR6|FullCR6]] | 3 | 12 |
| [[#JewelryCR5|JewelryCR5]] | 8 | 12 |
| [[#DLC3_6levelminibossLoot|DLC3_6levelminibossLoot]] | 9 | 12 |
| [[#DLC3_9levelminibossLoot|DLC3_9levelminibossLoot]] | 9 | 12 |
| [[#TrashLootNew6|TrashLootNew6]] | 11 | 11 |
| [[#TrashLootNew10|TrashLootNew10]] | 10 | 10 |
| [[#TrashLootNew5|TrashLootNew5]] | 10 | 10 |
| [[#TrashLootNew8|TrashLootNew8]] | 10 | 10 |
| [[#TrashLootNew9|TrashLootNew9]] | 10 | 10 |
| [[#FullCR5|FullCR5]] | 3 | 10 |
| [[#JewelryCR4|JewelryCR4]] | 8 | 10 |
| [[#TrashLootNew11|TrashLootNew11]] | 9 | 9 |
| [[#FullCR3|FullCR3]] | 3 | 9 |
| [[#FullCR4|FullCR4]] | 3 | 9 |
| [[#JewelryCR3|JewelryCR3]] | 8 | 9 |
| [[#TrashLootPotions3|TrashLootPotions3]] | 8 | 8 |
| [[#TrashLootNew4|TrashLootNew4]] | 7 | 7 |
| [[#CultistsLootInflictWoundsScrolls4|CultistsLootInflictWoundsScrolls4]] | 7 | 7 |
| [[#CultistsLootInflictWoundsScrolls5|CultistsLootInflictWoundsScrolls5]] | 7 | 7 |
| [[#JewelryCR2|JewelryCR2]] | 8 | 7 |
| [[#TrashLootPotions1|TrashLootPotions1]] | 6 | 6 |
| [[#TrashLootRustyWeapons|TrashLootRustyWeapons]] | 6 | 6 |
| [[#CultistsLootInflictWoundsScrolls3|CultistsLootInflictWoundsScrolls3]] | 7 | 6 |
| [[#FullCR1|FullCR1]] | 2 | 6 |
| [[#FullCR2|FullCR2]] | 3 | 6 |
| [[#JewelryCR1|JewelryCR1]] | 8 | 6 |
| [[#TrashLootNew2|TrashLootNew2]] | 5 | 5 |
| [[#CultistsLootInflictWoundsScrolls2|CultistsLootInflictWoundsScrolls2]] | 4 | 4 |
| [[#JewelryCR0|JewelryCR0]] | 7 | 4 |
| [[#RandomConsumable|RandomConsumable]] | 5 | 4 |
| [[#CultistsLootInflictWoundsScrolls1|CultistsLootInflictWoundsScrolls1]] | 3 | 3 |
| [[#TrashLootGold|TrashLootGold]] | 9 | 1 |

# Pick-one tables

## TrashLootAll
`Items/LootTables/ContainerTrashLoot/TrashLootAll.jbp` · `fc35de135fe07c345948f6b75aa65bd6`

- one of:
  - 25.0% · GoldCoins
  - 25.0% · table [[#TrashLootJewerly|TrashLootJewerly]]
  - 25.0% · table [[#TrashLootPotions1|TrashLootPotions1]]
  - 25.0% · table [[#TrashLootScrolls1|TrashLootScrolls1]]

**Flattened (52):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, ExquisitePearl, GoldCoins, GoldRing, GreenQuartz, Jade, Jasper, Moonstone, Pearl, Peridot, PotionOfCureLightWounds, PotionOfEnlargePerson, PotionOfMageArmor, PotionOfOfVanish, PotionOfReducePerson, PotionOfShieldOfFaith, ScrollOfBane, ScrollOfBless, ScrollOfBurningHands, ScrollOfColorSpray, ScrollOfCorrosiveTouch, ScrollOfCureLightWounds, ScrollOfDivineFavor, ScrollOfDoom, ScrollOfEarPiercingScream, ScrollOfEnlargePerson, ScrollOfExpeditiousRetreat, ScrollOfHurricaneBow, ScrollOfInflictLightWounds, ScrollOfMageArmor, ScrollOfMageShield, ScrollOfMagicMissile, ScrollOfProtectionFromChaos, ScrollOfProtectionFromEvil, ScrollOfProtectionFromGood, ScrollOfProtectionFromLaw, ScrollOfRayOfEnfeeblement, ScrollOfRayOfSickening, ScrollOfReducePerson, ScrollOfShieldOfFaith, ScrollOfShockingGrasp, ScrollOfSnowball, ScrollOfSummonMonsterISingle, ScrollOfTouchOfGracelessness, ScrollOfTrueStrike, ScrollOfVanish, SilverRing, Turquoise

## TrashLootGold
`Items/LootTables/ContainerTrashLoot/TrashLootGold.jbp` · `258b5b90ee0eff5448df1fc9155a8524`

- one of:
  - 2.2% · GoldCoins
  - 4.4% · GoldCoins
  - 6.7% · GoldCoins
  - 8.9% · GoldCoins
  - 11.1% · GoldCoins
  - 13.3% · GoldCoins
  - 15.6% · GoldCoins
  - 17.8% · GoldCoins
  - 20.0% · GoldCoins

**Flattened (1):** GoldCoins

## TrashLootJewerly
`Items/LootTables/ContainerTrashLoot/TrashLootJewerly.jbp` · `21f535ef656acb24ba2322a6acf6a813`

- one of:
  - 6.7% · Pearl
  - 6.7% · CopperRing
  - 6.7% · Agate
  - 6.7% · GreenQuartz
  - 6.7% · Turquoise
  - 6.7% · Jade
  - 6.7% · Citrine
  - 6.7% · SilverRing
  - 6.7% · ClearQuartz
  - 6.7% · Jasper
  - 6.7% · Bloodstone
  - 6.7% · Moonstone
  - 6.7% · ExquisitePearl
  - 6.7% · Peridot
  - 6.7% · GoldRing

**Flattened (15):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, ExquisitePearl, GoldRing, GreenQuartz, Jade, Jasper, Moonstone, Pearl, Peridot, SilverRing, Turquoise

## TrashLootNew1
`Items/LootTables/ContainerTrashLoot/TrashLootNew1.jbp` · `21e3f5303157c124fba4bc920be7b445`

- one of:
  - 5.9% · AdamantiteIngot
  - 5.9% · MithralIngot
  - 5.9% · RubyEncrustedRing
  - 5.9% · EmeraldNecklace
  - 5.9% · BlackPearlPendant
  - 5.9% · SapphireRing
  - 5.9% · MithralPocketMirror
  - 5.9% · Hematite
  - 5.9% · SilverEmbroideredPurse
  - 5.9% · PocketMirror
  - 5.9% · SilverDisk
  - 5.9% · GoldenTrinket
  - 5.9% · SilverBell
  - 5.9% · SilverStatuette
  - 5.9% · BoneNecklace
  - 5.9% · SilverSpoon
  - 5.9% · SilverEarring

**Flattened (17):** AdamantiteIngot, BlackPearlPendant, BoneNecklace, EmeraldNecklace, GoldenTrinket, Hematite, MithralIngot, MithralPocketMirror, PocketMirror, RubyEncrustedRing, SapphireRing, SilverBell, SilverDisk, SilverEarring, SilverEmbroideredPurse, SilverSpoon, SilverStatuette

## TrashLootNew10
`Items/LootTables/ContainerTrashLoot/TrashLootNew10.jbp` · `69becfb64a1c3da41872898986f31098`

- one of:
  - 10.0% · ShiningShell
  - 10.0% · Incense
  - 10.0% · SilverDisk
  - 10.0% · SilverEarring
  - 10.0% · EmeraldNecklace
  - 10.0% · GoldenChalice
  - 10.0% · TurquoisePendant
  - 10.0% · IvoryDice
  - 10.0% · SilverFrame
  - 10.0% · GildedHorn

**Flattened (10):** EmeraldNecklace, GildedHorn, GoldenChalice, Incense, IvoryDice, ShiningShell, SilverDisk, SilverEarring, SilverFrame, TurquoisePendant

## TrashLootNew11
`Items/LootTables/ContainerTrashLoot/TrashLootNew11.jbp` · `1b29c732cf1ebe74faf408e57a30815b`

- one of:
  - 11.1% · SilverStatuette
  - 11.1% · BundleofPaper
  - 11.1% · GoldenTrinket
  - 11.1% · SilverInkpot
  - 11.1% · SilverSpoon
  - 11.1% · SilverEarring
  - 11.1% · SilverDisk
  - 11.1% · Incense
  - 11.1% · ShiningShell

**Flattened (9):** BundleofPaper, GoldenTrinket, Incense, ShiningShell, SilverDisk, SilverEarring, SilverInkpot, SilverSpoon, SilverStatuette

## TrashLootNew2
`Items/LootTables/ContainerTrashLoot/TrashLootNew2.jbp` · `785cecccd0b3c3447adcb18e2776718a`

- one of:
  - 20.0% · GoldenIngot
  - 20.0% · SilverInkpot
  - 20.0% · GoldenEarring
  - 20.0% · GoldenAshtray
  - 20.0% · SilverPocketMirror

**Flattened (5):** GoldenAshtray, GoldenEarring, GoldenIngot, SilverInkpot, SilverPocketMirror

## TrashLootNew3
`Items/LootTables/ContainerTrashLoot/TrashLootNew3.jbp` · `2ad2becf90781e146a26895d963835ea`

- one of:
  - 8.3% · GoldenChalice
  - 8.3% · TurquoisePendant
  - 8.3% · IvoryDice
  - 8.3% · SilverFrame
  - 8.3% · GildedHorn
  - 8.3% · GoldenMedallion
  - 8.3% · GoldenSignet
  - 8.3% · CrystalBall
  - 8.3% · SilverPocketMirror
  - 8.3% · IvoryComb
  - 8.3% · GoldenStatuette
  - 8.3% · JadeClasp

**Flattened (12):** CrystalBall, GildedHorn, GoldenChalice, GoldenMedallion, GoldenSignet, GoldenStatuette, IvoryComb, IvoryDice, JadeClasp, SilverFrame, SilverPocketMirror, TurquoisePendant

## TrashLootNew4
`Items/LootTables/ContainerTrashLoot/TrashLootNew4.jbp` · `f9c94d9b39161074dbdf525f16018e80`

- one of:
  - 14.3% · BlackPearlPendant
  - 14.3% · SapphireRing
  - 14.3% · MithralPocketMirror
  - 14.3% · GoldenIngot
  - 14.3% · JasperCirclet
  - 14.3% · GoldEmbroideredCarpet
  - 14.3% · PlatinumPen

**Flattened (7):** BlackPearlPendant, GoldEmbroideredCarpet, GoldenIngot, JasperCirclet, MithralPocketMirror, PlatinumPen, SapphireRing

## TrashLootNew5
`Items/LootTables/ContainerTrashLoot/TrashLootNew5.jbp` · `98f6d3ab05316a045a3ad43a943b605e`

- one of:
  - 10.0% · CrystalBall
  - 10.0% · SilverPocketMirror
  - 10.0% · IvoryComb
  - 10.0% · GoldenStatuette
  - 10.0% · JadeClasp
  - 10.0% · GarnetEncrustedRing
  - 10.0% · SilverFlask
  - 10.0% · JadePin
  - 10.0% · CitrineNecklace
  - 10.0% · PyriteBrooch

**Flattened (10):** CitrineNecklace, CrystalBall, GarnetEncrustedRing, GoldenStatuette, IvoryComb, JadeClasp, JadePin, PyriteBrooch, SilverFlask, SilverPocketMirror

## TrashLootNew6
`Items/LootTables/ContainerTrashLoot/TrashLootNew6.jbp` · `d6eca22b68bcb294699b45dd25300b73`

- one of:
  - 9.1% · GarnetEncrustedRing
  - 9.1% · SilverFlask
  - 9.1% · JadePin
  - 9.1% · CitrineNecklace
  - 9.1% · JadeClasp
  - 9.1% · PyriteBrooch
  - 9.1% · SilverMedallion
  - 9.1% · DecoratedHilt
  - 9.1% · SilverIngot
  - 9.1% · Amber
  - 9.1% · SapphireRing

**Flattened (11):** Amber, CitrineNecklace, DecoratedHilt, GarnetEncrustedRing, JadeClasp, JadePin, PyriteBrooch, SapphireRing, SilverFlask, SilverIngot, SilverMedallion

## TrashLootNew7
`Items/LootTables/ContainerTrashLoot/TrashLootNew7.jbp` · `a2e93f6c03ac39444a801740b812274e`

- one of:
  - 7.7% · GarnetEncrustedRing
  - 7.7% · DecoratedHilt
  - 7.7% · SilverIngot
  - 7.7% · Amber
  - 7.7% · JadeClasp
  - 7.7% · SilverBuckle
  - 7.7% · EngravedBracelet
  - 7.7% · GoldenChain
  - 7.7% · Hematite
  - 7.7% · SilverEmbroideredPurse
  - 7.7% · SilverStatuette
  - 7.7% · BundleofPaper
  - 7.7% · GoldenTrinket

**Flattened (13):** Amber, BundleofPaper, DecoratedHilt, EngravedBracelet, GarnetEncrustedRing, GoldenChain, GoldenTrinket, Hematite, JadeClasp, SilverBuckle, SilverEmbroideredPurse, SilverIngot, SilverStatuette

## TrashLootNew8
`Items/LootTables/ContainerTrashLoot/TrashLootNew8.jbp` · `5381b0ec559a3c54986e83e1319e6300`

- one of:
  - 10.0% · Hematite
  - 10.0% · SilverEmbroideredPurse
  - 10.0% · SilverStatuette
  - 10.0% · BundleofPaper
  - 10.0% · GoldenTrinket
  - 10.0% · SilverInkpot
  - 10.0% · GoldenEarring
  - 10.0% · SilverBell
  - 10.0% · TopazEncrustedRing
  - 10.0% · PocketMirror

**Flattened (10):** BundleofPaper, GoldenEarring, GoldenTrinket, Hematite, PocketMirror, SilverBell, SilverEmbroideredPurse, SilverInkpot, SilverStatuette, TopazEncrustedRing

## TrashLootNew9
`Items/LootTables/ContainerTrashLoot/TrashLootNew9.jbp` · `c8bcf9edc18f1204dbff4f94f1444d92`

- one of:
  - 10.0% · SilverInkpot
  - 10.0% · GoldenEarring
  - 10.0% · SilverBell
  - 10.0% · TopazEncrustedRing
  - 10.0% · PocketMirror
  - 10.0% · SilverChain
  - 10.0% · AgateEncrustedEarring
  - 10.0% · BoneNecklace
  - 10.0% · AmethystEncrustedRing
  - 10.0% · SilverSpoon

**Flattened (10):** AgateEncrustedEarring, AmethystEncrustedRing, BoneNecklace, GoldenEarring, PocketMirror, SilverBell, SilverChain, SilverInkpot, SilverSpoon, TopazEncrustedRing

## TrashLootPotions1
`Items/LootTables/ContainerTrashLoot/TrashLootPotions1.jbp` · `3efd087fda2196044a3fef26608a61a6`

- one of:
  - 16.7% · PotionOfCureLightWounds
  - 16.7% · PotionOfEnlargePerson
  - 16.7% · PotionOfShieldOfFaith
  - 16.7% · PotionOfMageArmor
  - 16.7% · PotionOfReducePerson
  - 16.7% · PotionOfOfVanish

**Flattened (6):** PotionOfCureLightWounds, PotionOfEnlargePerson, PotionOfMageArmor, PotionOfOfVanish, PotionOfReducePerson, PotionOfShieldOfFaith

## TrashLootPotions2
`Items/LootTables/ContainerTrashLoot/TrashLootPotions2.jbp` · `daaaacba759e51748a9c8b6611e2c43e`

- one of:
  - 5.9% · PotionOfAid
  - 5.9% · PotionOfBarkskin
  - 5.9% · PotionOfBearsEndurance
  - 5.9% · PotionOfBlur
  - 5.9% · PotionOfBullsStrength
  - 5.9% · PotionOfCatsGrace
  - 5.9% · PotionOfCureModerateWounds
  - 5.9% · PotionOfEaglesSplendor
  - 5.9% · PotionOfFoxsCunning
  - 5.9% · PotionOfInvisibility
  - 5.9% · PotionOfOwlsWisdom
  - 5.9% · PotionOfProtectionFromArrows
  - 5.9% · PotionOfResistAcid
  - 5.9% · PotionOfResistCold
  - 5.9% · PotionOfResistElectricity
  - 5.9% · PotionOfResistFire
  - 5.9% · PotionOfRestorationLesser

**Flattened (17):** PotionOfAid, PotionOfBarkskin, PotionOfBearsEndurance, PotionOfBlur, PotionOfBullsStrength, PotionOfCatsGrace, PotionOfCureModerateWounds, PotionOfEaglesSplendor, PotionOfFoxsCunning, PotionOfInvisibility, PotionOfOwlsWisdom, PotionOfProtectionFromArrows, PotionOfResistAcid, PotionOfResistCold, PotionOfResistElectricity, PotionOfResistFire, PotionOfRestorationLesser

## TrashLootPotions3
`Items/LootTables/ContainerTrashLoot/TrashLootPotions3.jbp` · `14b795fc11723cf46aae78d0f9c9aa91`

- one of:
  - 12.5% · PotionOfCureSeriousWounds
  - 12.5% · PotionOfDisplacement
  - 12.5% · PotionOfHeroism
  - 12.5% · PotionOfProtectionFromAcid
  - 12.5% · PotionOfProtectionFromCold
  - 12.5% · PotionOfProtectionFromElectricity
  - 12.5% · PotionOfProtectionFromFire
  - 12.5% · PotionOfRemoveBlindness

**Flattened (8):** PotionOfCureSeriousWounds, PotionOfDisplacement, PotionOfHeroism, PotionOfProtectionFromAcid, PotionOfProtectionFromCold, PotionOfProtectionFromElectricity, PotionOfProtectionFromFire, PotionOfRemoveBlindness

## TrashLootRustyWeapons
`Items/LootTables/ContainerTrashLoot/TrashLootRustyWeapons.jbp` · `558ab77281d94aafb98769e5f30dc0ab`

- one of:
  - 16.7% · StandardBardiche_Rusty
  - 16.7% · StandardDagger_Rusty
  - 16.7% · StandardFlail_Rusty
  - 16.7% · StandardLongbow_Rotten
  - 16.7% · StandardLongsword_Rusty
  - 16.7% · StandardShortsword_Rusty

**Flattened (6):** StandardBardiche_Rusty, StandardDagger_Rusty, StandardFlail_Rusty, StandardLongbow_Rotten, StandardLongsword_Rusty, StandardShortsword_Rusty

## TrashLootScrolls1
`Items/LootTables/ContainerTrashLoot/TrashLootScrolls1.jbp` · `fb1c3344f3ff1b8419f94920c1146843`

- one of:
  - 3.3% · ScrollOfBless
  - 3.3% · ScrollOfCureLightWounds
  - 3.3% · ScrollOfBane
  - 3.3% · ScrollOfBurningHands
  - 3.3% · ScrollOfColorSpray
  - 3.3% · ScrollOfCorrosiveTouch
  - 3.3% · ScrollOfDivineFavor
  - 3.3% · ScrollOfDoom
  - 3.3% · ScrollOfEarPiercingScream
  - 3.3% · ScrollOfEnlargePerson
  - 3.3% · ScrollOfExpeditiousRetreat
  - 3.3% · ScrollOfHurricaneBow
  - 3.3% · ScrollOfInflictLightWounds
  - 3.3% · ScrollOfMageArmor
  - 3.3% · ScrollOfMageShield
  - 3.3% · ScrollOfMagicMissile
  - 3.3% · ScrollOfProtectionFromChaos
  - 3.3% · ScrollOfProtectionFromEvil
  - 3.3% · ScrollOfProtectionFromGood
  - 3.3% · ScrollOfProtectionFromLaw
  - 3.3% · ScrollOfRayOfEnfeeblement
  - 3.3% · ScrollOfRayOfSickening
  - 3.3% · ScrollOfReducePerson
  - 3.3% · ScrollOfShieldOfFaith
  - 3.3% · ScrollOfShockingGrasp
  - 3.3% · ScrollOfSnowball
  - 3.3% · ScrollOfSummonMonsterISingle
  - 3.3% · ScrollOfTouchOfGracelessness
  - 3.3% · ScrollOfTrueStrike
  - 3.3% · ScrollOfVanish

**Flattened (30):** ScrollOfBane, ScrollOfBless, ScrollOfBurningHands, ScrollOfColorSpray, ScrollOfCorrosiveTouch, ScrollOfCureLightWounds, ScrollOfDivineFavor, ScrollOfDoom, ScrollOfEarPiercingScream, ScrollOfEnlargePerson, ScrollOfExpeditiousRetreat, ScrollOfHurricaneBow, ScrollOfInflictLightWounds, ScrollOfMageArmor, ScrollOfMageShield, ScrollOfMagicMissile, ScrollOfProtectionFromChaos, ScrollOfProtectionFromEvil, ScrollOfProtectionFromGood, ScrollOfProtectionFromLaw, ScrollOfRayOfEnfeeblement, ScrollOfRayOfSickening, ScrollOfReducePerson, ScrollOfShieldOfFaith, ScrollOfShockingGrasp, ScrollOfSnowball, ScrollOfSummonMonsterISingle, ScrollOfTouchOfGracelessness, ScrollOfTrueStrike, ScrollOfVanish

## TrashLootScrolls2
`Items/LootTables/ContainerTrashLoot/TrashLootScrolls2.jbp` · `c7797f417bc6a0b45a3320f3b9dff6b3`

- one of:
  - 2.9% · ScrollOfAcidArrow
  - 2.9% · ScrollOfCureModerateWounds
  - 2.9% · ScrollOfScorchingRay
  - 2.9% · ScrollOfAid
  - 2.9% · ScrollOfBearsEndurance
  - 2.9% · ScrollOfBlindnessWizard
  - 2.9% · ScrollOfBlur
  - 2.9% · ScrollOfBoneshaker
  - 2.9% · ScrollOfBullsStrength
  - 2.9% · ScrollOfBurningArc
  - 2.9% · ScrollOfCatsGrace
  - 2.9% · ScrollOfEaglesSplendor
  - 2.9% · ScrollOfFalseLife
  - 2.9% · ScrollOfFindTraps
  - 2.9% · ScrollOfFoxsCunning
  - 2.9% · ScrollOfFrigidTouch
  - 2.9% · ScrollOfGlitterdust
  - 2.9% · ScrollOfHideousLaughter
  - 2.9% · ScrollOfHoldPersonCleric
  - 2.9% · ScrollOfInflictModerateWounds
  - 2.9% · ScrollOfInvisibility
  - 2.9% · ScrollOfOwlsWisdom
  - 2.9% · ScrollOfProtectionFromArrows
  - 2.9% · ScrollOfProtectionFromChaosCommunal
  - 2.9% · ScrollOfProtectionFromEvilCommunal
  - 2.9% · ScrollOfProtectionFromGoodCommunal
  - 2.9% · ScrollOfProtectionFromLawCommunal
  - 2.9% · ScrollOfRemoveParalysis
  - 2.9% · ScrollOfResistAcid
  - 2.9% · ScrollOfResistCold
  - 2.9% · ScrollOfResistElectricity
  - 2.9% · ScrollOfResistFire
  - 2.9% · ScrollOfRestorationLesser
  - 2.9% · ScrollOfSummonMonsterIId3
  - 2.9% · ScrollOfSummonMonsterIISingle

**Flattened (35):** ScrollOfAcidArrow, ScrollOfAid, ScrollOfBearsEndurance, ScrollOfBlindnessWizard, ScrollOfBlur, ScrollOfBoneshaker, ScrollOfBullsStrength, ScrollOfBurningArc, ScrollOfCatsGrace, ScrollOfCureModerateWounds, ScrollOfEaglesSplendor, ScrollOfFalseLife, ScrollOfFindTraps, ScrollOfFoxsCunning, ScrollOfFrigidTouch, ScrollOfGlitterdust, ScrollOfHideousLaughter, ScrollOfHoldPersonCleric, ScrollOfInflictModerateWounds, ScrollOfInvisibility, ScrollOfOwlsWisdom, ScrollOfProtectionFromArrows, ScrollOfProtectionFromChaosCommunal, ScrollOfProtectionFromEvilCommunal, ScrollOfProtectionFromGoodCommunal, ScrollOfProtectionFromLawCommunal, ScrollOfRemoveParalysis, ScrollOfResistAcid, ScrollOfResistCold, ScrollOfResistElectricity, ScrollOfResistFire, ScrollOfRestorationLesser, ScrollOfScorchingRay, ScrollOfSummonMonsterIISingle, ScrollOfSummonMonsterIId3

## TrashLootScrolls3
`Items/LootTables/ContainerTrashLoot/TrashLootScrolls3.jbp` · `e7099df5604e5df4a9b275e6efbf3702`

- one of:
  - 3.0% · ScrollOfCureSeriousWounds
  - 3.0% · ScrollOfFireball
  - 3.0% · ScrollOfHaste
  - 3.0% · ScrollOfHoldPerson
  - 3.0% · ScrollOfBestowCurseDeterioration
  - 3.0% · ScrollOfBestowCurseFeebleBody
  - 3.0% · ScrollOfBestowCurseIdiocy
  - 3.0% · ScrollOfBestowCurseWeakness
  - 3.0% · ScrollOfBlindnessCleric
  - 3.0% · ScrollOfDisplacement
  - 3.0% · ScrollOfHeroism
  - 3.0% · ScrollOfHoldPersonWizard
  - 3.0% · ScrollOfInflictSeriousWounds
  - 3.0% · ScrollOfLlightningBolt
  - 3.0% · ScrollOfPrayer
  - 3.0% · ScrollOfProtectionFromAcid
  - 3.0% · ScrollOfProtectionFromArrowsCommunal
  - 3.0% · ScrollOfProtectionFromCold
  - 3.0% · ScrollOfProtectionFromElectricity
  - 3.0% · ScrollOfProtectionFromFire
  - 3.0% · ScrollOfRemoveBlindness
  - 3.0% · ScrollOfResistAcidCommunal
  - 3.0% · ScrollOfResistColdCommunal
  - 3.0% · ScrollOfResistElectricityCommunal
  - 3.0% · ScrollOfResistFireCommunal
  - 3.0% · ScrollOfSearingLight
  - 3.0% · ScrollOfSlow
  - 3.0% · ScrollOfStinkingCloud
  - 3.0% · ScrollOfSummonMonsterIIId3
  - 3.0% · ScrollOfSummonMonsterIIId4plus1
  - 3.0% · ScrollOfSummonMonsterIIISingle
  - 3.0% · ScrollOfVampiricTouch
  - 3.0% · ScrollOfVengefulComets

**Flattened (33):** ScrollOfBestowCurseDeterioration, ScrollOfBestowCurseFeebleBody, ScrollOfBestowCurseIdiocy, ScrollOfBestowCurseWeakness, ScrollOfBlindnessCleric, ScrollOfCureSeriousWounds, ScrollOfDisplacement, ScrollOfFireball, ScrollOfHaste, ScrollOfHeroism, ScrollOfHoldPerson, ScrollOfHoldPersonWizard, ScrollOfInflictSeriousWounds, ScrollOfLlightningBolt, ScrollOfPrayer, ScrollOfProtectionFromAcid, ScrollOfProtectionFromArrowsCommunal, ScrollOfProtectionFromCold, ScrollOfProtectionFromElectricity, ScrollOfProtectionFromFire, ScrollOfRemoveBlindness, ScrollOfResistAcidCommunal, ScrollOfResistColdCommunal, ScrollOfResistElectricityCommunal, ScrollOfResistFireCommunal, ScrollOfSearingLight, ScrollOfSlow, ScrollOfStinkingCloud, ScrollOfSummonMonsterIIISingle, ScrollOfSummonMonsterIIId3, ScrollOfSummonMonsterIIId4plus1, ScrollOfVampiricTouch, ScrollOfVengefulComets

## TrashLootScrolls4
`Items/LootTables/ContainerTrashLoot/TrashLootScrolls4.jbp` · `5d2cefc0bcdcd6c4d92bc50634f25275`

- one of:
  - 4.3% · ScrollOfBestowCurseDeteriorationWizard
  - 4.3% · ScrollOfBestowCurseFeebleBodyWizard
  - 4.3% · ScrollOfBestowCurseIdiocyWizard
  - 4.3% · ScrollOfBestowCurseWeaknessWizard
  - 4.3% · ScrollOfBoneshatterWizard
  - 4.3% · ScrollOfControlledFireball
  - 4.3% · ScrollOfCrushingDespair
  - 4.3% · ScrollOfCureCriticalWounds
  - 4.3% · ScrollOfDimensionDoor
  - 4.3% · ScrollOfDivinePower
  - 4.3% · ScrollOfFalseLifeGreater
  - 4.3% · ScrollOfFreedomOfMovement
  - 4.3% · ScrollOfInflictCriticalWounds
  - 4.3% · ScrollOfInvisibilityGreater
  - 4.3% · ScrollOfPhantasmalKiller
  - 4.3% · ScrollOfProtectionFromAcidCommunal
  - 4.3% · ScrollOfProtectionFromColdCommunal
  - 4.3% · ScrollOfProtectionFromElectricityCommunal
  - 4.3% · ScrollOfProtectionFromFireCommunal
  - 4.3% · ScrollOfStoneskin
  - 4.3% · ScrollOfSummonMonsterIVd3
  - 4.3% · ScrollOfSummonMonsterIVd4plus1
  - 4.3% · ScrollOfSummonMonsterIVSingle

**Flattened (23):** ScrollOfBestowCurseDeteriorationWizard, ScrollOfBestowCurseFeebleBodyWizard, ScrollOfBestowCurseIdiocyWizard, ScrollOfBestowCurseWeaknessWizard, ScrollOfBoneshatterWizard, ScrollOfControlledFireball, ScrollOfCrushingDespair, ScrollOfCureCriticalWounds, ScrollOfDimensionDoor, ScrollOfDivinePower, ScrollOfFalseLifeGreater, ScrollOfFreedomOfMovement, ScrollOfInflictCriticalWounds, ScrollOfInvisibilityGreater, ScrollOfPhantasmalKiller, ScrollOfProtectionFromAcidCommunal, ScrollOfProtectionFromColdCommunal, ScrollOfProtectionFromElectricityCommunal, ScrollOfProtectionFromFireCommunal, ScrollOfStoneskin, ScrollOfSummonMonsterIVSingle, ScrollOfSummonMonsterIVd3, ScrollOfSummonMonsterIVd4plus1

## TrashLootStandardWeaponsAndArmor
`Items/LootTables/ContainerTrashLoot/TrashLootStandardWeaponsAndArmor.jbp` · `6414d0eccbb66364bb1ef9f57599fc5c`

- one of:
  - 7.1% · Buckler
  - 7.1% · LightShield
  - 7.1% · HeavyShield
  - 7.1% · StandardClub
  - 7.1% · StandardHeavyMace
  - 7.1% · StandardShortspear
  - 7.1% · StandardBattleaxe
  - 7.1% · StandardFlail
  - 7.1% · StandardHeavyPick
  - 7.1% · StandardLongsword
  - 7.1% · StandardRapier
  - 7.1% · StandardRapier
  - 7.1% · StandardScimitar
  - 7.1% · StandardWarhammer

**Flattened (13):** Buckler, HeavyShield, LightShield, StandardBattleaxe, StandardClub, StandardFlail, StandardHeavyMace, StandardHeavyPick, StandardLongsword, StandardRapier, StandardScimitar, StandardShortspear, StandardWarhammer

## CultistsLootClericScrolls1
`Items/LootTables/CultistsLootClericScrolls1.jbp` · `668d29eefe4b614459ef48abad5efeb0`

- one of:
  - 5.9% · ScrollOfBless
  - 5.9% · ScrollOfCureLightWounds
  - 5.9% · ScrollOfBane
  - 5.9% · ScrollOfDivineFavor
  - 5.9% · ScrollOfDoom
  - 5.9% · ScrollOfInflictLightWounds
  - 5.9% · ScrollOfProtectionFromGood
  - 5.9% · ScrollOfProtectionFromLaw
  - 5.9% · ScrollOfShieldOfFaith
  - 5.9% · ScrollOfRemoveSickness
  - 5.9% · ScrollOfSummonMonsterISingle
  - 5.9% · ScrollOfHazeOfDreams
  - 5.9% · ScrollOfUnbreakableHeart
  - 5.9% · ScrollOfFirebelly
  - 5.9% · ScrollOfRayOfSickening
  - 5.9% · ScrollOfRemoveFear
  - 5.9% · ScrollOfCauseFear

**Flattened (17):** ScrollOfBane, ScrollOfBless, ScrollOfCauseFear, ScrollOfCureLightWounds, ScrollOfDivineFavor, ScrollOfDoom, ScrollOfFirebelly, ScrollOfHazeOfDreams, ScrollOfInflictLightWounds, ScrollOfProtectionFromGood, ScrollOfProtectionFromLaw, ScrollOfRayOfSickening, ScrollOfRemoveFear, ScrollOfRemoveSickness, ScrollOfShieldOfFaith, ScrollOfSummonMonsterISingle, ScrollOfUnbreakableHeart

## CultistsLootClericScrolls2
`Items/LootTables/CultistsLootClericScrolls2.jbp` · `2f5065b304152f749b5d99221f8bd19b`

- one of:
  - 4.0% · ScrollOfAid
  - 4.0% · ScrollOfBearsEndurance
  - 4.0% · ScrollOfBoneshaker
  - 4.0% · ScrollOfBullsStrength
  - 4.0% · ScrollOfCureModerateWounds
  - 4.0% · ScrollOfDelayPoison
  - 4.0% · ScrollOfEaglesSplendor
  - 4.0% · ScrollOfEffortlessArmor
  - 4.0% · ScrollOfFindTraps
  - 4.0% · ScrollOfInflictModerateWounds
  - 4.0% · ScrollOfOwlsWisdom
  - 4.0% · ScrollOfProtectionFromGoodCommunal
  - 4.0% · ScrollOfProtectionFromLawCommunal
  - 4.0% · ScrollOfRemoveParalysis
  - 4.0% · ScrollOfResistAcid
  - 4.0% · ScrollOfResistCold
  - 4.0% · ScrollOfResistElectricity
  - 4.0% · ScrollOfResistFire
  - 4.0% · ScrollOfRestorationLesser
  - 4.0% · ScrollOfSoundBurst
  - 4.0% · ScrollOfHoldPersonCleric
  - 4.0% · ScrollOfSummonElementalSmallAir
  - 4.0% · ScrollOfSummonElementalSmallEarth
  - 4.0% · ScrollOfSummonElementalSmallFire
  - 4.0% · ScrollOfSummonElementalSmallWater

**Flattened (25):** ScrollOfAid, ScrollOfBearsEndurance, ScrollOfBoneshaker, ScrollOfBullsStrength, ScrollOfCureModerateWounds, ScrollOfDelayPoison, ScrollOfEaglesSplendor, ScrollOfEffortlessArmor, ScrollOfFindTraps, ScrollOfHoldPersonCleric, ScrollOfInflictModerateWounds, ScrollOfOwlsWisdom, ScrollOfProtectionFromGoodCommunal, ScrollOfProtectionFromLawCommunal, ScrollOfRemoveParalysis, ScrollOfResistAcid, ScrollOfResistCold, ScrollOfResistElectricity, ScrollOfResistFire, ScrollOfRestorationLesser, ScrollOfSoundBurst, ScrollOfSummonElementalSmallAir, ScrollOfSummonElementalSmallEarth, ScrollOfSummonElementalSmallFire, ScrollOfSummonElementalSmallWater

## CultistsLootInflictWoundsScrolls1
`Items/LootTables/CultistsLootInflictWoundsScrolls1.jbp` · `ecca3d41f6014d4b9debbb2dd7d928ba`

- one of:
  - 50.0% · ScrollOfInflictLightWounds
  - 33.3% · ScrollOfInflictModerateWounds
  - 16.7% · ScrollOfInflictSeriousWounds

**Flattened (3):** ScrollOfInflictLightWounds, ScrollOfInflictModerateWounds, ScrollOfInflictSeriousWounds

## CultistsLootInflictWoundsScrolls2
`Items/LootTables/CultistsLootInflictWoundsScrolls2.jbp` · `3e31128b842e47cc851c17f9486262e4`

- one of:
  - 33.3% · ScrollOfInflictLightWounds
  - 33.3% · ScrollOfInflictModerateWounds
  - 22.2% · ScrollOfInflictSeriousWounds
  - 11.1% · ScrollOfInflictCriticalWounds

**Flattened (4):** ScrollOfInflictCriticalWounds, ScrollOfInflictLightWounds, ScrollOfInflictModerateWounds, ScrollOfInflictSeriousWounds

## CultistsLootInflictWoundsScrolls3
`Items/LootTables/CultistsLootInflictWoundsScrolls3.jbp` · `19f67f18bfe441519667fb607aef313b`

- one of:
  - 10.0% · ScrollOfInflictLightWounds
  - 10.0% · ScrollOfInflictModerateWounds
  - 30.0% · ScrollOfInflictSeriousWounds
  - 20.0% · ScrollOfInflictCriticalWounds
  - 10.0% · ScrollOfInflictLightWoundsMass
  - 10.0% · ScrollOfInflictModerateWoundsMass
  - 10.0% · ScrollOfInflictModerateWoundsMass

**Flattened (6):** ScrollOfInflictCriticalWounds, ScrollOfInflictLightWounds, ScrollOfInflictLightWoundsMass, ScrollOfInflictModerateWounds, ScrollOfInflictModerateWoundsMass, ScrollOfInflictSeriousWounds

## CultistsLootInflictWoundsScrolls4
`Items/LootTables/CultistsLootInflictWoundsScrolls4.jbp` · `9b305208cdfd495aa81d41755ebb04dc`

- one of:
  - 8.3% · ScrollOfInflictLightWounds
  - 8.3% · ScrollOfInflictModerateWounds
  - 16.7% · ScrollOfInflictSeriousWounds
  - 25.0% · ScrollOfInflictCriticalWounds
  - 16.7% · ScrollOfInflictLightWoundsMass
  - 16.7% · ScrollOfInflictModerateWoundsMass
  - 8.3% · ScrollOfHarm

**Flattened (7):** ScrollOfHarm, ScrollOfInflictCriticalWounds, ScrollOfInflictLightWounds, ScrollOfInflictLightWoundsMass, ScrollOfInflictModerateWounds, ScrollOfInflictModerateWoundsMass, ScrollOfInflictSeriousWounds

## CultistsLootInflictWoundsScrolls5
`Items/LootTables/CultistsLootInflictWoundsScrolls5.jbp` · `6298d668928e4fad94df7cb16b33355d`

- one of:
  - 7.1% · ScrollOfInflictLightWounds
  - 7.1% · ScrollOfInflictModerateWounds
  - 14.3% · ScrollOfInflictSeriousWounds
  - 21.4% · ScrollOfInflictCriticalWounds
  - 14.3% · ScrollOfInflictLightWoundsMass
  - 14.3% · ScrollOfInflictModerateWoundsMass
  - 21.4% · ScrollOfHarm

**Flattened (7):** ScrollOfHarm, ScrollOfInflictCriticalWounds, ScrollOfInflictLightWounds, ScrollOfInflictLightWoundsMass, ScrollOfInflictModerateWounds, ScrollOfInflictModerateWoundsMass, ScrollOfInflictSeriousWounds

## CultistsLootWizardScrolls1
`Items/LootTables/CultistsLootWizardScrolls1.jbp` · `fd7de353f3ffea5408a90357fb9c1563`

- one of:
  - 5.9% · ScrollOfBurningHands
  - 5.9% · ScrollOfCauseFear
  - 5.9% · ScrollOfColorSpray
  - 5.9% · ScrollOfCorrosiveTouch
  - 5.9% · ScrollOfEarPiercingScream
  - 5.9% · ScrollOfEnlargePerson
  - 5.9% · ScrollOfExpeditiousRetreat
  - 5.9% · ScrollOfGrease
  - 5.9% · ScrollOfMageArmor
  - 5.9% · ScrollOfMagicMissile
  - 5.9% · ScrollOfRayOfEnfeeblement
  - 5.9% · ScrollOfRayOfSickening
  - 5.9% · ScrollOfReducePerson
  - 5.9% · ScrollOfSnowball
  - 5.9% · ScrollOfVanish
  - 5.9% · ScrollOfSummonMonsterISingle
  - 5.9% · ScrollOfHypnotism

**Flattened (17):** ScrollOfBurningHands, ScrollOfCauseFear, ScrollOfColorSpray, ScrollOfCorrosiveTouch, ScrollOfEarPiercingScream, ScrollOfEnlargePerson, ScrollOfExpeditiousRetreat, ScrollOfGrease, ScrollOfHypnotism, ScrollOfMageArmor, ScrollOfMagicMissile, ScrollOfRayOfEnfeeblement, ScrollOfRayOfSickening, ScrollOfReducePerson, ScrollOfSnowball, ScrollOfSummonMonsterISingle, ScrollOfVanish

## CultistsLootWizardScrolls2
`Items/LootTables/CultistsLootWizardScrolls2.jbp` · `6954ffc4f9ce8cb45b0206e9241e0dc4`

- one of:
  - 5.9% · ScrollOfAcidArrow
  - 5.9% · ScrollOfBlindnessWizard
  - 5.9% · ScrollOfBlur
  - 5.9% · ScrollOfBurningArc
  - 5.9% · ScrollOfCatsGrace
  - 5.9% · ScrollOfCreatePit
  - 5.9% · ScrollOfFalseLife
  - 5.9% · ScrollOfFoxsCunning
  - 5.9% · ScrollOfGlitterdust
  - 5.9% · ScrollOfInvisibility
  - 5.9% · ScrollOfScare
  - 5.9% · ScrollOfScorchingRay
  - 5.9% · ScrollOfWeb
  - 5.9% · ScrollOfSummonMonsterIISingle
  - 5.9% · ScrollOfSummonMonsterIId3
  - 5.9% · ScrollOfMoltenOrb
  - 5.9% · ScrollOfSenseVitals

**Flattened (17):** ScrollOfAcidArrow, ScrollOfBlindnessWizard, ScrollOfBlur, ScrollOfBurningArc, ScrollOfCatsGrace, ScrollOfCreatePit, ScrollOfFalseLife, ScrollOfFoxsCunning, ScrollOfGlitterdust, ScrollOfInvisibility, ScrollOfMoltenOrb, ScrollOfScare, ScrollOfScorchingRay, ScrollOfSenseVitals, ScrollOfSummonMonsterIISingle, ScrollOfSummonMonsterIId3, ScrollOfWeb

## FullCR1
`Items/LootTables/FullCR1.jbp` · `680e5869c87ee9a4f8a8c35b0f7532d9`

- one of:
  - 80.0% · table [[#FullVariant2CR1|FullVariant2CR1]]
  - 20.0% · table [[#FullVariant1CR1|FullVariant1CR1]]

**Flattened (6):** Agate, CopperRing, GoldCoins, GreenQuartz, Pearl, SilverRing

## FullCR2
`Items/LootTables/FullCR2.jbp` · `3471d9d8b34c8194ab36cff0d4201f54`

- one of:
  - 60.0% · table [[#FullVariant2CR2|FullVariant2CR2]]
  - 20.0% · table [[#FullVariant2CR2|FullVariant2CR2]]
  - 20.0% · table [[#FullVariant3CR2|FullVariant3CR2]]

**Flattened (6):** Agate, CopperRing, GoldCoins, GreenQuartz, Pearl, SilverRing

## FullCR3
`Items/LootTables/FullCR3.jbp` · `b9195cd4ec8889944bbdf42804aa5e6f`

- one of:
  - 60.0% · table [[#FullVariant1CR3|FullVariant1CR3]]
  - 20.0% · table [[#FullVariant2CR3|FullVariant2CR3]]
  - 20.0% · table [[#FullVariant3CR3|FullVariant3CR3]]

**Flattened (9):** Agate, Citrine, CopperRing, GoldCoins, GreenQuartz, Jade, Pearl, SilverRing, Turquoise

## FullCR4
`Items/LootTables/FullCR4.jbp` · `ecc6736af5a25ea49b3c0aa8e5a9dce8`

- one of:
  - 60.0% · table [[#FullVariant2CR4|FullVariant2CR4]]
  - 20.0% · table [[#FullVariant2CR4|FullVariant2CR4]]
  - 20.0% · table [[#FullVariant3CR4|FullVariant3CR4]]

**Flattened (9):** Agate, Citrine, CopperRing, GoldCoins, GreenQuartz, Jade, Pearl, SilverRing, Turquoise

## FullCR5
`Items/LootTables/FullCR5.jbp` · `54f748817428f294a88130f71802c97b`

- one of:
  - 60.0% · table [[#FullVariant2CR5|FullVariant2CR5]]
  - 20.0% · table [[#FullVariant2CR5|FullVariant2CR5]]
  - 20.0% · table [[#FullVariant3CR5|FullVariant3CR5]]

**Flattened (10):** Agate, Citrine, ClearQuartz, CopperRing, GoldCoins, GreenQuartz, Jade, Pearl, SilverRing, Turquoise

## FullCR6
`Items/LootTables/FullCR6.jbp` · `6719419b648bec34a8ceaaf54d99eaef`

- one of:
  - 60.0% · table [[#FullVariant2CR6|FullVariant2CR6]]
  - 20.0% · table [[#FullVariant2CR6|FullVariant2CR6]]
  - 20.0% · table [[#FullVariant3CR6|FullVariant3CR6]]

**Flattened (12):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, GoldCoins, GreenQuartz, Jade, Jasper, Pearl, SilverRing, Turquoise

## FullCR7
`Items/LootTables/FullCR7.jbp` · `b9c9cdb8a05f5104eb414769ee90c4ad`

- one of:
  - 60.0% · table [[#FullVariant2CR7|FullVariant2CR7]]
  - 20.0% · table [[#FullVariant2CR7|FullVariant2CR7]]
  - 20.0% · table [[#FullVariant3CR7|FullVariant3CR7]]
- one of:
  - 33.3% · table [[#FullCR1|FullCR1]]
  - 33.3% · table [[#FullCR3|FullCR3]]
  - 33.3% · table [[#FullCR4|FullCR4]]

**Flattened (13):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, GoldCoins, GoldRing, GreenQuartz, Jade, Jasper, Pearl, SilverRing, Turquoise

## FullCR8
`Items/LootTables/FullCR8.jbp` · `8f1561ef898e45c4c9baf49cfab58c25`

- one of:
  - 60.0% · table [[#FullVariant2CR8|FullVariant2CR8]]
  - 20.0% · table [[#FullVariant2CR8|FullVariant2CR8]]
  - 20.0% · table [[#FullVariant3CR8|FullVariant3CR8]]
- one of:
  - 33.3% · table [[#FullCR4|FullCR4]]
  - 33.3% · table [[#FullCR5|FullCR5]]
  - 33.3% · table [[#FullCR6|FullCR6]]

**Flattened (15):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, ExquisitePearl, GoldCoins, GoldRing, GreenQuartz, Jade, Jasper, Moonstone, Pearl, SilverRing, Turquoise

## FullCR9
`Items/LootTables/FullCR9.jbp` · `730e23111838f014f8e4033f828f839c`

- one of:
  - 60.0% · table [[#FullVariant2CR9|FullVariant2CR9]]
  - 20.0% · table [[#FullVariant2CR9|FullVariant2CR9]]
  - 20.0% · table [[#FullVariant3CR9|FullVariant3CR9]]

**Flattened (15):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, ExquisitePearl, GoldCoins, GoldRing, GreenQuartz, Jade, Jasper, Moonstone, Pearl, SilverRing, Turquoise

## FullVariant3CR9
`Items/LootTables/FullVariant3CR9.jbp` · `e534c653fd057d343b21f64fd128a6ec`

- table [[#FullCR8|FullCR8]]
- one of:
  - 33.3% · table [[#FullCR3|FullCR3]]
  - 33.3% · table [[#FullCR4|FullCR4]]
  - 33.3% · table [[#FullCR5|FullCR5]]

**Flattened (15):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, ExquisitePearl, GoldCoins, GoldRing, GreenQuartz, Jade, Jasper, Moonstone, Pearl, SilverRing, Turquoise

## JewelryCR0
`Items/LootTables/JewelryCR0.jbp` · `c01720f462ff9804eb65c1e09f270501`

- one of:
  - 25.0% · table [[#Coins5|Coins5]]
  - 20.0% · GoldCoins
  - 15.0% · table [[#Coins2|Coins2]]
  - 17.5% · Pearl
  - 10.0% · CopperRing
  - 2.5% · Agate
  - 10.0% · table [[#Coins10|Coins10]]

**Flattened (4):** Agate, CopperRing, GoldCoins, Pearl

## JewelryCR1
`Items/LootTables/JewelryCR1.jbp` · `611846dd39638e3428998da092bb17e6`

- one of:
  - 52.0% · table [[#JewelryCR0|JewelryCR0]]
  - 14.0% · table [[#Coins10|Coins10]]
  - 10.0% · CopperRing
  - 8.0% · Agate
  - 6.0% · GreenQuartz
  - 2.0% · SilverRing
  - 6.0% · table [[#Coins20|Coins20]]
  - 2.0% · table [[#Coins30|Coins30]]

**Flattened (6):** Agate, CopperRing, GoldCoins, GreenQuartz, Pearl, SilverRing

## JewelryCR2
`Items/LootTables/JewelryCR2.jbp` · `788e7212c372e6d4bab1499fa2e4872c`

- one of:
  - 26.1% · table [[#JewelryCR0|JewelryCR0]]
  - 21.7% · table [[#JewelryCR1|JewelryCR1]]
  - 10.9% · Turquoise
  - 15.2% · Agate
  - 10.9% · GreenQuartz
  - 4.3% · SilverRing
  - 6.5% · table [[#Coins20|Coins20]]
  - 4.3% · table [[#Coins30|Coins30]]

**Flattened (7):** Agate, CopperRing, GoldCoins, GreenQuartz, Pearl, SilverRing, Turquoise

## JewelryCR3
`Items/LootTables/JewelryCR3.jbp` · `04a88c15a5f04cf48885b7da7f1756f5`

- one of:
  - 20.0% · table [[#JewelryCR0|JewelryCR0]]
  - 22.0% · table [[#JewelryCR1|JewelryCR1]]
  - 12.0% · Turquoise
  - 14.0% · Jade
  - 12.0% · Citrine
  - 6.0% · SilverRing
  - 8.0% · table [[#JewelryCR2|JewelryCR2]]
  - 6.0% · table [[#Coins30|Coins30]]

**Flattened (9):** Agate, Citrine, CopperRing, GoldCoins, GreenQuartz, Jade, Pearl, SilverRing, Turquoise

## JewelryCR4
`Items/LootTables/JewelryCR4.jbp` · `d187f457ab063e545bb03a571f886e65`

- one of:
  - 6.0% · table [[#JewelryCR0|JewelryCR0]]
  - 8.0% · table [[#JewelryCR1|JewelryCR1]]
  - 20.0% · ClearQuartz
  - 20.0% · Jade
  - 18.0% · Citrine
  - 12.0% · SilverRing
  - 8.0% · table [[#JewelryCR2|JewelryCR2]]
  - 8.0% · table [[#JewelryCR3|JewelryCR3]]

**Flattened (10):** Agate, Citrine, ClearQuartz, CopperRing, GoldCoins, GreenQuartz, Jade, Pearl, SilverRing, Turquoise

## JewelryCR5
`Items/LootTables/JewelryCR5.jbp` · `498ed7cafc318844db86418085ab963e`

- one of:
  - 16.0% · table [[#JewelryCR4|JewelryCR4]]
  - 6.0% · table [[#JewelryCR1|JewelryCR1]]
  - 26.0% · ClearQuartz
  - 14.0% · Bloodstone
  - 10.0% · Jasper
  - 14.0% · table [[#Coins40|Coins40]]
  - 6.0% · table [[#JewelryCR2|JewelryCR2]]
  - 8.0% · table [[#JewelryCR3|JewelryCR3]]

**Flattened (12):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, GoldCoins, GreenQuartz, Jade, Jasper, Pearl, SilverRing, Turquoise

## JewelryCR6
`Items/LootTables/JewelryCR6.jbp` · `c8d223433f2dbfc4080569ea7f4792db`

- one of:
  - 8.0% · table [[#JewelryCR4|JewelryCR4]]
  - 4.0% · GoldRing
  - 22.0% · table [[#Coins50|Coins50]]
  - 24.0% · Bloodstone
  - 22.0% · Jasper
  - 8.0% · table [[#Coins40|Coins40]]
  - 4.0% · SilverRing
  - 8.0% · table [[#JewelryCR3|JewelryCR3]]

**Flattened (13):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, GoldCoins, GoldRing, GreenQuartz, Jade, Jasper, Pearl, SilverRing, Turquoise

## JewelryCR7
`Items/LootTables/JewelryCR7.jbp` · `1261afb3a6229b848ac3a52b67a6d587`

- one of:
  - 6.0% · table [[#JewelryCR4|JewelryCR4]]
  - 8.0% · table [[#JewelryCR5|JewelryCR5]]
  - 24.0% · Moonstone
  - 24.0% · Bloodstone
  - 6.0% · ExquisitePearl
  - 10.0% · table [[#Coins40|Coins40]]
  - 10.0% · table [[#Coins50|Coins50]]
  - 12.0% · table [[#Coins75|Coins75]]

**Flattened (14):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, ExquisitePearl, GoldCoins, GreenQuartz, Jade, Jasper, Moonstone, Pearl, SilverRing, Turquoise

## JewelryCR8
`Items/LootTables/JewelryCR8.jbp` · `2e8f24a9e196a634390b2f2f5e1cc539`

- one of:
  - 4.0% · table [[#JewelryCR6|JewelryCR6]]
  - 6.0% · table [[#JewelryCR7|JewelryCR7]]
  - 20.0% · Moonstone
  - 24.0% · Peridot
  - 6.0% · ExquisitePearl
  - 8.0% · table [[#Coins100|Coins100]]
  - 12.0% · table [[#Coins150|Coins150]]
  - 8.0% · table [[#Coins75|Coins75]]
  - 12.0% · GoldRing

**Flattened (16):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, ExquisitePearl, GoldCoins, GoldRing, GreenQuartz, Jade, Jasper, Moonstone, Pearl, Peridot, SilverRing, Turquoise

## RandomConsumable
`Items/LootTables/RandomConsumable.jbp` · `b359d8639ae5274449eb3799056fe8f7`

- one of:
  - 27.3% · PotionOfCureLightWounds
  - 27.3% · ScrollOfCureLightWounds
  - 18.2% · ScrollOfCureSeriousWounds
  - 18.2% · PotionOfCureModerateWounds
  - 9.1% · ScrollOfCureSeriousWounds

**Flattened (4):** PotionOfCureLightWounds, PotionOfCureModerateWounds, ScrollOfCureLightWounds, ScrollOfCureSeriousWounds

## DLC3_6levelminibossLoot
`Units/Monsters/DLC3_Mobs/DLC3_Tir1_Armies/DLC3_CultistsDemonsUndead-0cr-17cr/DLC3_6levelminibossLoot.jbp` · `e2620334c84f40d2a3543a3d39bb9780`

- CloakOfResistance2
- RingOfProtection2
- AmuletOfNaturalArmor2
- one of:
  - 11.1% · MetamagicRodLesserBolster
  - 11.1% · MetamagicRodLesserEmpower
  - 11.1% · MetamagicRodLesserExtend
  - 11.1% · MetamagicRodLesserMaximize
  - 11.1% · MetamagicRodLesserPersistent
  - 11.1% · MetamagicRodLesserQuicken
  - 11.1% · MetamagicRodLesserReach
  - 11.1% · MetamagicRodLesserSelective
  - 11.1% · MetamagicRodLesserKinetic

**Flattened (12):** AmuletOfNaturalArmor2, CloakOfResistance2, MetamagicRodLesserBolster, MetamagicRodLesserEmpower, MetamagicRodLesserExtend, MetamagicRodLesserKinetic, MetamagicRodLesserMaximize, MetamagicRodLesserPersistent, MetamagicRodLesserQuicken, MetamagicRodLesserReach, MetamagicRodLesserSelective, RingOfProtection2

## DLC3_9levelminibossLoot
`Units/Monsters/DLC3_Mobs/DLC3_Tir1_Armies/DLC3_CultistsDemonsUndead-0cr-17cr/DLC3_9levelminibossLoot.jbp` · `657374aa97ca47e99d9ce9ba7c068c79`

- CloakOfResistance2
- RingOfProtection2
- AmuletOfNaturalArmor2
- one of:
  - 11.1% · MetamagicRodLesserBolster
  - 11.1% · MetamagicRodLesserEmpower
  - 11.1% · MetamagicRodLesserExtend
  - 11.1% · MetamagicRodLesserMaximize
  - 11.1% · MetamagicRodLesserPersistent
  - 11.1% · MetamagicRodLesserQuicken
  - 11.1% · MetamagicRodLesserReach
  - 11.1% · MetamagicRodLesserSelective
  - 11.1% · MetamagicRodLesserKinetic

**Flattened (12):** AmuletOfNaturalArmor2, CloakOfResistance2, MetamagicRodLesserBolster, MetamagicRodLesserEmpower, MetamagicRodLesserExtend, MetamagicRodLesserKinetic, MetamagicRodLesserMaximize, MetamagicRodLesserPersistent, MetamagicRodLesserQuicken, MetamagicRodLesserReach, MetamagicRodLesserSelective, RingOfProtection2

# Sub-tables (no pick-one roll of their own)

## FullVariant2CR1
`Items/LootTables/FullVariant2CR1.jbp` · `f3478935553862a42922896eb675d736`

- table [[#JewelryCR0|JewelryCR0]] ×2

**Flattened (4):** Agate, CopperRing, GoldCoins, Pearl

## FullVariant1CR1
`Items/LootTables/FullVariant1CR1.jbp` · `88f980e807adbd240915949162b92771`

- table [[#JewelryCR1|JewelryCR1]]

**Flattened (6):** Agate, CopperRing, GoldCoins, GreenQuartz, Pearl, SilverRing

## FullVariant2CR2
`Items/LootTables/FullVariant2CR2.jbp` · `20ed508e75530b04d98307a9f20d251d`

- table [[#JewelryCR1|JewelryCR1]]
- table [[#JewelryCR0|JewelryCR0]]

**Flattened (6):** Agate, CopperRing, GoldCoins, GreenQuartz, Pearl, SilverRing

## FullVariant3CR2
`Items/LootTables/FullVariant3CR2.jbp` · `1680a03f9d7eec94aaebaeb8d31b04ed`

- table [[#JewelryCR0|JewelryCR0]] ×3

**Flattened (4):** Agate, CopperRing, GoldCoins, Pearl

## FullVariant1CR3
`Items/LootTables/FullVariant1CR3.jbp` · `a4c378dd9abf42d46b3454e2a2320346`

- table [[#JewelryCR3|JewelryCR3]]

**Flattened (9):** Agate, Citrine, CopperRing, GoldCoins, GreenQuartz, Jade, Pearl, SilverRing, Turquoise

## FullVariant2CR3
`Items/LootTables/FullVariant2CR3.jbp` · `be8a23a1e64906b44ba5946875fe6440`

- table [[#JewelryCR2|JewelryCR2]]
- table [[#JewelryCR0|JewelryCR0]]

**Flattened (7):** Agate, CopperRing, GoldCoins, GreenQuartz, Pearl, SilverRing, Turquoise

## FullVariant3CR3
`Items/LootTables/FullVariant3CR3.jbp` · `72a07fd8279c89e41938f147047e21af`

- table [[#JewelryCR1|JewelryCR1]] ×2

**Flattened (6):** Agate, CopperRing, GoldCoins, GreenQuartz, Pearl, SilverRing

## FullVariant2CR4
`Items/LootTables/FullVariant2CR4.jbp` · `9883e02abfec7c540926f659e04f73a9`

- table [[#JewelryCR3|JewelryCR3]]
- table [[#JewelryCR1|JewelryCR1]]

**Flattened (9):** Agate, Citrine, CopperRing, GoldCoins, GreenQuartz, Jade, Pearl, SilverRing, Turquoise

## FullVariant3CR4
`Items/LootTables/FullVariant3CR4.jbp` · `e3000b43ed222834b8c19b0192723c55`

- table [[#JewelryCR2|JewelryCR2]] ×2

**Flattened (7):** Agate, CopperRing, GoldCoins, GreenQuartz, Pearl, SilverRing, Turquoise

## FullVariant2CR5
`Items/LootTables/FullVariant2CR5.jbp` · `d16ccfbf949d563488882023fd16286d`

- table [[#JewelryCR4|JewelryCR4]]
- table [[#JewelryCR1|JewelryCR1]]

**Flattened (10):** Agate, Citrine, ClearQuartz, CopperRing, GoldCoins, GreenQuartz, Jade, Pearl, SilverRing, Turquoise

## FullVariant3CR5
`Items/LootTables/FullVariant3CR5.jbp` · `fb39c3edb2dfd7e41b8adf8435bdbb4e`

- table [[#JewelryCR3|JewelryCR3]] ×2

**Flattened (9):** Agate, Citrine, CopperRing, GoldCoins, GreenQuartz, Jade, Pearl, SilverRing, Turquoise

## FullVariant2CR6
`Items/LootTables/FullVariant2CR6.jbp` · `395d186f7974de844bd3d7b6f3f2ba61`

- table [[#JewelryCR5|JewelryCR5]]
- table [[#JewelryCR1|JewelryCR1]]

**Flattened (12):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, GoldCoins, GreenQuartz, Jade, Jasper, Pearl, SilverRing, Turquoise

## FullVariant3CR6
`Items/LootTables/FullVariant3CR6.jbp` · `adfc64cbc4cc16f4aabc1ba63475bfb9`

- table [[#JewelryCR4|JewelryCR4]]
- table [[#JewelryCR3|JewelryCR3]]

**Flattened (10):** Agate, Citrine, ClearQuartz, CopperRing, GoldCoins, GreenQuartz, Jade, Pearl, SilverRing, Turquoise

## FullVariant2CR7
`Items/LootTables/FullVariant2CR7.jbp` · `c76271fc52b901243a1967343aa77be3`

- table [[#JewelryCR6|JewelryCR6]]
- table [[#JewelryCR1|JewelryCR1]]

**Flattened (13):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, GoldCoins, GoldRing, GreenQuartz, Jade, Jasper, Pearl, SilverRing, Turquoise

## FullVariant3CR7
`Items/LootTables/FullVariant3CR7.jbp` · `eac3978f85da54947bd5dcc73c5297f7`

- table [[#JewelryCR4|JewelryCR4]] ×2

**Flattened (10):** Agate, Citrine, ClearQuartz, CopperRing, GoldCoins, GreenQuartz, Jade, Pearl, SilverRing, Turquoise

## FullVariant2CR8
`Items/LootTables/FullVariant2CR8.jbp` · `44287ce36dd776a4e97be19e3b86eae3`

- table [[#JewelryCR7|JewelryCR7]]
- table [[#JewelryCR4|JewelryCR4]]

**Flattened (14):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, ExquisitePearl, GoldCoins, GreenQuartz, Jade, Jasper, Moonstone, Pearl, SilverRing, Turquoise

## FullVariant3CR8
`Items/LootTables/FullVariant3CR8.jbp` · `d28af50318ba7f84fb8764ce55b4f32d`

- table [[#JewelryCR6|JewelryCR6]]
- table [[#JewelryCR5|JewelryCR5]]

**Flattened (13):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, GoldCoins, GoldRing, GreenQuartz, Jade, Jasper, Pearl, SilverRing, Turquoise

## FullVariant2CR9
`Items/LootTables/FullVariant2CR9.jbp` · `a2727b895fb006649945b350235a0f04`

- table [[#FullCR8|FullCR8]]
- table [[#JewelryCR7|JewelryCR7]]

**Flattened (15):** Agate, Bloodstone, Citrine, ClearQuartz, CopperRing, ExquisitePearl, GoldCoins, GoldRing, GreenQuartz, Jade, Jasper, Moonstone, Pearl, SilverRing, Turquoise

## Coins5
`Items/LootTables/Coins5.jbp` · `62ca3fdb54d52b24184d145f1c5b3d7d`

- GoldCoins ×3–7

**Flattened (1):** GoldCoins

## Coins2
`Items/LootTables/Coins2.jbp` · `e03aaadc4a67c614d94a2ecfd68e5e27`

- GoldCoins ×2

**Flattened (1):** GoldCoins

## Coins10
`Items/LootTables/Coins10.jbp` · `182247c9a4bfb9244b86cdc80b7d61da`

- GoldCoins ×5–15

**Flattened (1):** GoldCoins

## Coins20
`Items/LootTables/Coins20.jbp` · `ac2688376c1b7ad48bec88aa491d84b2`

- GoldCoins ×10–30

**Flattened (1):** GoldCoins

## Coins30
`Items/LootTables/Coins30.jbp` · `3ea3fbb492dbc374f8390b1eabd47f89`

- GoldCoins ×15–45

**Flattened (1):** GoldCoins

## Coins40
`Items/LootTables/Coins40.jbp` · `b35f245c5f343c84a98ed81aa06e95c4`

- GoldCoins ×20–60

**Flattened (1):** GoldCoins

## Coins50
`Items/LootTables/Coins50.jbp` · `4659bc7422a6b9d43a2580294961b1ff`

- GoldCoins ×25–75

**Flattened (1):** GoldCoins

## Coins75
`Items/LootTables/Coins75.jbp` · `ddd750beedf0559489ce237380a1ed0d`

- GoldCoins ×40–110

**Flattened (1):** GoldCoins

## Coins100
`Items/LootTables/Coins100.jbp` · `f90fec33f5c025047be387824361054f`

- GoldCoins ×60–140

**Flattened (1):** GoldCoins

## Coins150
`Items/LootTables/Coins150.jbp` · `0141e55c7d570a94196a033e477fb41c`

- GoldCoins ×70–230

**Flattened (1):** GoldCoins
