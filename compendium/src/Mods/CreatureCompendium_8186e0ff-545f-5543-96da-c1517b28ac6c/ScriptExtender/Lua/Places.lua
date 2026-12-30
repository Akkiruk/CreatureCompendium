-- where our creatures live. every spot gets filled once per save, dead ones stay dead

local SPOTS = Ext.Require("Spots.lua")
local EVIL = "64321d50-d516-b1b2-cfac-2eb773de1ff6"
local NEUTRAL = "cfb709b3-220f-9682-bcfb-6f0d8837462e"

-- these have their own people next to some of our spots
local NEIGHBOURS = {
    mmm = "1b215646-6200-451a-9c4a-b21406f69edd", -- Many More Monsters
    vue = "4b83dd7a-0d18-4d6b-a6d3-e540a17c43de", -- Valkrana's Undead Encounters
    kota = "26eeb4f5-1f6e-3c3a-eb53-db64a707dd82", -- Knowledge of the Ancients
    dee = "ea4f827e-2da8-616d-24f5-6882a126a25a", -- Dynamic Extra Encounters
}

local function freeSpot(spot)
    for key, mod in pairs(NEIGHBOURS) do
        if spot[key] and Ext.Mod.IsModLoaded(mod) then return spot[key] end
    end
    return spot
end

Ext.Vars.RegisterModVariable(ModuleUUID, "Placed", {})
Ext.Vars.RegisterModVariable(ModuleUUID, "KeptXP", {})
Ext.Vars.RegisterModVariable(ModuleUUID, "Leaving", {})

local function wanted(creature)
    return not MCM or MCM.Get("place_creatures") ~= false and MCM.Get("place_" .. creature) ~= false
end

-- big bodies don't fit everywhere, so step around until one does
local function create(spot)
    local at = freeSpot(spot)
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

-- For taking the mod out of a save: everybody of ours goes, dead ones too, and nobody comes back.
-- Creatures on another map aren't loaded, those have to wait until somebody goes there.
local MAPS = { WLD_Main_A = "the Wilderness", CRE_Main_A = "the Mountain Pass", SCL_Main_A = "the Shadow-Cursed Lands",
    BGO_Main_A = "Rivington", CTY_Main_A = "the Lower City" }
local LATER = { BGO_Main_A = true, CTY_Main_A = true }     -- from act 3 there's no way back to the others

local function clear(level)
    for _, creature in ipairs(Ext.Entity.GetAllEntitiesWithComponent("ServerCharacter")) do
        local template = creature.ServerCharacter.Template
        if template and template.Name:find("^Compendium_") and creature.Uuid then
            creature.ServerCharacter.Temporary = true       -- characters only ever get deleted when they have this
            Osi.RequestDeleteTemporary(creature.Uuid.EntityUuid)
        end
    end
    for _, member in pairs(Osi.DB_PartyMembers:Get(nil)) do
        for _, status in pairs(Ext.Entity.Get(member[1]).StatusContainer.Statuses) do
            if status:find("^COMPENDIUM_") then Osi.RemoveStatus(member[1], status) end
        end
    end
    local vars = Ext.Vars.GetModVariables(ModuleUUID)
    local placed, left = vars.Placed or {}, {}
    for _, spot in ipairs(SPOTS) do
        if spot.level == level then
            placed[spot.name] = nil
        elseif placed[spot.name] and LATER[spot.level] == LATER[level] then
            left[MAPS[spot.level]] = true
        end
    end
    vars.Placed = placed
    local names = {}
    for name in pairs(left) do names[#names + 1] = name end
    if #names == 0 then return "They're all gone. Save the game now, then you can take the mod out." end
    return "They're gone from this map. There are still some in " .. table.concat(names, " and ")
        .. ". Go there once and they disappear by themselves, then save the game and take the mod out."
end

Leave:SetRequestHandler(function(_, peerId)
    local host = Osi.GetHostCharacter()
    if Osi.GetReservedUserID(host) ~= peerId - peerId % 65536 + 1 then return { said = "Only the host can do this." } end
    if Osi.IsInCombat(host) == 1 then return { said = "Finish the fight first." } end
    Ext.Vars.GetModVariables(ModuleUUID).Leaving = true
    return { said = clear(Osi.GetRegion(host)), done = true }
end)

local function fill(level)
    local vars = Ext.Vars.GetModVariables(ModuleUUID)
    if vars.Leaving then
        if next(vars.Placed or {}) then
            local said = clear(level)
            -- the loading screen is still up now
            Ext.Timer.WaitFor(5000, function() Osi.OpenMessageBox(Osi.GetHostCharacter(), "Creature Compendium: " .. said) end)
        end
        return
    end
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
