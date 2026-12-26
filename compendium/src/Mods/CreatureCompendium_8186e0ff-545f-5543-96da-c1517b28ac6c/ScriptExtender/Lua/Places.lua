-- where our creatures live. every spot gets filled once per save, dead ones stay dead

local SPOTS = Ext.Require("Spots.lua")
local EVIL = "64321d50-d516-b1b2-cfac-2eb773de1ff6"
local NEUTRAL = "cfb709b3-220f-9682-bcfb-6f0d8837462e"

Ext.Vars.RegisterModVariable(ModuleUUID, "Placed", {})

local function wanted(creature)
    return not MCM or MCM.Get("place_creatures") ~= false and MCM.Get("place_" .. creature) ~= false
end

-- big bodies don't fit everywhere, so step around until one does
local function create(spot)
    for reach = 0, 4 do
        for turn = 0, reach > 0 and 315 or 0, 45 do
            local x = spot.x + reach * math.sin(math.rad(turn))
            local z = spot.z + reach * math.cos(math.rad(turn))
            local guid = Osi.CreateAt(spot.what, x, spot.y, z, 0, 0, "")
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

local function fill(level)
    local vars = Ext.Vars.GetModVariables(ModuleUUID)
    local placed = vars.Placed or {}
    for _, spot in ipairs(SPOTS) do
        if spot.level == level and not placed[spot.name] and wanted(spot.creature) then
            put(spot, placed)
            vars.Placed = placed
        end
    end
end

Ext.Osiris.RegisterListener("LevelGameplayStarted", 2, "after", fill)
