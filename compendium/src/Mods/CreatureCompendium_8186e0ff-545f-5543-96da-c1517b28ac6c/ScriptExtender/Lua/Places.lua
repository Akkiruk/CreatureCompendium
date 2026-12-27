-- where our creatures live. every spot gets filled once per save, dead ones stay dead

local SPOTS = Ext.Require("Spots.lua")
local EVIL = "64321d50-d516-b1b2-cfac-2eb773de1ff6"
local NEUTRAL = "cfb709b3-220f-9682-bcfb-6f0d8837462e"

-- Many More Monsters has its own people next to some of our spots
local crowded = Ext.Mod.IsModLoaded("1b215646-6200-451a-9c4a-b21406f69edd")

Ext.Vars.RegisterModVariable(ModuleUUID, "Placed", {})
Ext.Vars.RegisterModVariable(ModuleUUID, "KeptXP", {})

local function wanted(creature)
    return not MCM or MCM.Get("place_creatures") ~= false and MCM.Get("place_" .. creature) ~= false
end

-- big bodies don't fit everywhere, so step around until one does
local function create(spot)
    local at = crowded and spot.mmm or spot
    for reach = 0, 4 do
        for turn = 0, reach > 0 and 315 or 0, 45 do
            local x = at.x + reach * math.sin(math.rad(turn))
            local z = at.z + reach * math.cos(math.rad(turn))
            local guid = Osi.CreateAt(spot.what, x, at.y, z, 0, 0, "")
            if guid then return guid end
        end
    end
end

local function put(spot, placed)
    local guid = create(spot)
    if not guid then
        Ext.Utils.PrintWarning("Creature Compendium: no room for " .. spot.name)
        return
    end
    placed[spot.name] = guid
    Osi.SetFaction(guid, spot.lurks and NEUTRAL or spot.faction or EVIL)
    if spot.faces and placed[spot.faces] then Osi.SteerTo(guid, placed[spot.faces], 1) end
    for _, status in ipairs(spot.has or {}) do Osi.ApplyStatus(guid, status, -1, 1, guid) end
    if spot.lurks then      -- Lurking.lua wakes it
        for _, status in ipairs({ spot.lurks, "COMPENDIUM_LURKING", "COMPENDIUM_LURKING_FAR" }) do
            Osi.ApplyStatus(guid, status, -1, 1, guid)
        end
        Osi.SetStoryDisplayName(guid, Ext.Loca.GetTranslatedString(spot.called))     -- it wants the words, not the handle
        Osi.SetCanJoinCombat(guid, 0)
    end
    if spot.dead then Osi.Die(guid, 0, "NULL_00000000-0000-0000-0000-000000000000", 0, 1) end
end

-- the game writes down what a creature is worth when it appears, emptying XPReward later does nothing
local function setXP()
    local vars = Ext.Vars.GetModVariables(ModuleUUID)
    local kept = vars.KeptXP or {}
    local pays = not MCM or MCM.Get("give_xp") ~= false
    for name, guid in pairs(vars.Placed or {}) do
        local creature = Ext.Entity.Get(guid)
        local worth = creature and creature.ServerExperienceGaveOut
        if worth and pays and kept[name] then
            worth.Experience, kept[name] = kept[name], nil
        elseif worth and not pays and worth.Experience > 0 then
            kept[name], worth.Experience = worth.Experience, 0
        end
    end
    vars.KeptXP = kept
end

local function fill(level)
    local vars = Ext.Vars.GetModVariables(ModuleUUID)
    local placed = vars.Placed or {}
    for _, spot in ipairs(SPOTS) do
        if spot.level == level and not placed[spot.name] and wanted(spot.creature) then
            put(spot, placed)
            vars.Placed = placed
        end
    end
    Ext.Timer.WaitFor(1000, setXP)
end

Ext.Osiris.RegisterListener("LevelGameplayStarted", 2, "after", fill)
Ext.Events.SessionLoaded:Subscribe(function()
    local mcmEvents = Ext.ModEvents.BG3MCM
    if not mcmEvents then return end
    local function changed(setting)
        if setting.modUUID == ModuleUUID then setXP() end
    end
    mcmEvents.MCM_Setting_Saved:Subscribe(changed)
    mcmEvents.MCM_Setting_Reset:Subscribe(changed)
end)
