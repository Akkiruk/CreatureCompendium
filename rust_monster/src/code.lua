-- it goes for metal: marks who has the most of it, and a sword on the floor is worth a turn

local METAL = "abadcad5-9229-4999-8c7a-cd557ff2c95c"
local FEEDS = "Compendium_Rust_Monster_Scent"

local function ironOn(guid)
    local count = 0
    for _, slot in ipairs({ "Breast", "Helmet", "Gloves", "Boots", "Melee Main Weapon", "Melee Offhand Weapon" }) do
        local item = Osi.GetEquippedItem(guid, slot)
        if item and Osi.IsTagged(item, METAL) == 1 then count = count + (slot == "Breast" and 2 or 1) end
    end
    return count
end

Ext.Osiris.RegisterListener("TurnStarted", 1, "after", function(bug)
    if Osi.HasPassive(bug, FEEDS) == 0 then return end
    local best, most = nil, 0
    for _, row in ipairs(Osi.DB_Players:Get(nil)) do
        local iron = Osi.IsInCombat(row[1]) == 1 and Osi.IsDead(row[1]) == 0 and ironOn(row[1]) or 0
        if iron > most then best, most = row[1], iron end
    end
    if best then Osi.ApplyStatus(best, "COMPENDIUM_RUST_MONSTER_WANTED", 6, 1, bug) end
end)

local function onFloor(item)
    if Osi.Exists(item) == 0 or Osi.IsItem(item) == 0 or Osi.IsTagged(item, METAL) == 0 then return end
    for _, bug in ipairs(Near(item, FEEDS, 6)) do
        if Osi.IsInCombat(bug) == 1 and Osi.HasActiveStatus(bug, "COMPENDIUM_RUST_MONSTER_FULL") == 0 then
            Osi.SteerTo(bug, item, 0)
            Osi.ApplyStatus(bug, "COMPENDIUM_RUST_MONSTER_BUSY", 6, 1, bug)
            Osi.ApplyStatus(bug, "COMPENDIUM_RUST_MONSTER_FULL", 18, 1, bug)
        end
    end
end

Ext.Osiris.RegisterListener("DroppedBy", 2, "after", onFloor)
Ext.Osiris.RegisterListener("OnThrown", 7, "after", function(item)
    Ext.Timer.WaitFor(1500, function() onFloor(item) end)
end)
