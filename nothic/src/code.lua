-- the secret a nothic blurts out, the potion it's sitting on, and who it wants most

local POTION = "d47006e9-8a51-453d-b200-9e0d42e9bbab"
local GREATER_POTION = "e3b95c96-dc26-40fe-bfc0-baa05e1abd20"
local SLOTS = { "Helmet", "Breast", "Cloak", "Gloves", "Boots", "Amulet", "Ring", "Ring2", "Melee Main Weapon",
    "Melee Offhand Weapon", "Ranged Main Weapon", "Ranged Offhand Weapon" }
-- by rarity number, uncommon to legendary
local WORTH = { 1, 3, 6, 10 }

local ABOUT = {
    Astarion = "@secret_astarion", Gale = "@secret_gale", Shadowheart = "@secret_shadowheart",
    Laezel = "@secret_laezel", Wyll = "@secret_wyll", Karlach = "@secret_karlach",
    Halsin = "@secret_halsin", Minthara = "@secret_minthara", Jaheira = "@secret_jaheira", Minsc = "@secret_minsc",
    DarkUrge = "@secret_durge", Artificer = "@secret_artificer",
    Barbarian = "@secret_barbarian", Bard = "@secret_bard", Cleric = "@secret_cleric", Druid = "@secret_druid",
    Fighter = "@secret_fighter", Monk = "@secret_monk", Paladin = "@secret_paladin", Ranger = "@secret_ranger",
    Rogue = "@secret_rogue", Sorcerer = "@secret_sorcerer", Warlock = "@secret_warlock", Wizard = "@secret_wizard",
}
local ANYONE = { "@secret_1", "@secret_2", "@secret_3", "@secret_4", "@secret_5" }
local WORM = "@secret_worm"

local said = {}
local chosen = {}

local function isNothic(guid)
    return Osi.HasPassive(guid, "Compendium_Nothic_KeenSight") == 1
end

local function secretAbout(guid)
    local entity = Ext.Entity.Get(guid)
    local lines = {}
    if entity.Origin then lines[1] = ABOUT[entity.Origin.Origin] end
    for _, class in ipairs(entity.Classes and entity.Classes.Classes or {}) do
        local info = Ext.StaticData.Get(class.ClassUUID, "ClassDescription")
        lines[#lines + 1] = info and ABOUT[info.Name]
    end
    if Osi.IsPartyMember(guid, 0) == 1 then lines[#lines + 1] = WORM end
    for _, line in ipairs(lines) do
        if not said[line .. guid] then
            said[line .. guid] = true
            return line
        end
    end
    return ANYONE[math.random(#ANYONE)]
end

Ext.Osiris.RegisterListener("StatusApplied", 4, "after", function(target, status, nothic)
    if status ~= "COMPENDIUM_NOTHIC_KNOWN" or not isNothic(nothic) then return end
    Osi.QRY_StartDialog_Fixed(secretAbout(target), nothic)
end)

local function forget(who, nothic)
    if Osi.HasActiveStatus(who, "COMPENDIUM_NOTHIC_KNOWN") == 0 then return end
    local status = Ext.Entity.Get(who).ServerCharacter:GetStatus("COMPENDIUM_NOTHIC_KNOWN")
    if status and status.CauseGUID == nothic:sub(-36) then
        Osi.RemoveStatus(who, "COMPENDIUM_NOTHIC_KNOWN")
    end
end

-- hurting it breaks its concentration on you, but only if it's the one that knows
Ext.Osiris.RegisterListener("AttackedBy", 7, "after", function(nothic, _, attacker, _, damage)
    if damage > 0 then forget(attacker, nothic) end
end)
Ext.Osiris.RegisterListener("Died", 1, "after", function(who)
    if not isNothic(who) then return end
    for _, row in ipairs(Osi.DB_Players:Get(nil)) do forget(row[1], who) end
end)

local function potionOf(nothic)
    return Osi.GetLevel(nothic) > 7 and GREATER_POTION or POTION
end

local function magicWorn(guid)
    local total = 0
    for _, slot in ipairs(SLOTS) do
        local item = Osi.GetEquippedItem(guid, slot)
        local value = item and Ext.Entity.Get(item).Value
        total = total + (value and WORTH[value.Rarity] or 0)
    end
    return total
end

local function pickWhoToRob(nothic, combat)
    local richest, most = nil, 0
    for _, row in ipairs(Osi.DB_Is_InCombat:Get(nil, combat)) do
        if Osi.IsEnemy(nothic, row[1]) == 1 then
            local worn = magicWorn(row[1])
            if worn > most then richest, most = row[1], worn end
        end
    end
    if richest then Osi.ApplyStatus(richest, "COMPENDIUM_NOTHIC_COVETED", -1, 1, nothic) end
end

Ext.Osiris.RegisterListener("EnteredCombat", 2, "after", function(who, combat)
    if Osi.IsCharacter(who) == 0 or not isNothic(who) then return end
    -- two in three got their hands on a potion
    if Osi.GetVarInteger(who, "CompendiumStash") == 0 then
        Osi.SetVarInteger(who, "CompendiumStash", 1)
        if math.random(3) > 1 then
            Osi.TemplateAddTo(potionOf(who), who, 1, 0)
            Osi.ApplyStatus(who, "COMPENDIUM_NOTHIC_STASH", -1, 1, who)
        end
    end
    if chosen[combat] then return end
    chosen[combat] = true
    -- everyone else is still joining on this tick
    Ext.Timer.WaitFor(500, function() pickWhoToRob(who, combat) end)
end)

Ext.Osiris.RegisterListener("CombatEnded", 1, "after", function(combat)
    chosen[combat] = nil
end)

-- drunk, or lifted out of its pocket before it could
Ext.Osiris.RegisterListener("CastedSpell", 5, "after", function(who, spell)
    if spell == "Shout_Compendium_Nothic_Drink" then Osi.TemplateRemoveFrom(potionOf(who), who, 1) end
end)
Ext.Osiris.RegisterListener("TemplateRemovedFromUser", 3, "after", function(template, _, who)
    if not isNothic(who) then return end
    local potion = potionOf(who)
    if template:sub(-36) == potion and Osi.TemplateIsInInventory(potion, who) == 0 then
        Osi.RemoveStatus(who, "COMPENDIUM_NOTHIC_STASH")
    end
end)
