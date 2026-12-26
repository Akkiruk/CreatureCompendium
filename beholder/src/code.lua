-- hands out which eyes are open this turn, the spells check for the status

local STALKS = "Compendium_Beholder_Stalks"
local RAYS = { "DISINTEGRATE", "DEATH", "FEAR", "SLEEP", "STONE", "HOLD", "FLING", "CHARM", "DRAIN" }

Talk(STALKS, {
    fight = { "@say_fight_1", "@say_fight_2", "@say_fight_3" },
    hurt = { "@say_hurt_1", "@say_hurt_2" },
    Zone_Compendium_Beholder_Antimagic = { "@say_cone_1", "@say_cone_2" },
    Target_Compendium_Beholder_Ray = { "@say_ray_1", "@say_ray_2" },
})

local function openEyes(guid)
    local left = { table.unpack(RAYS) }
    for _ = 1, Osi.GetHitpointsPercentage(guid) < 50 and 3 or 2 do
        local ray = table.remove(left, math.random(#left))
        Osi.ApplyStatus(guid, "COMPENDIUM_BEHOLDER_READY_" .. ray, 6, 1, guid)
    end
end

Ext.Osiris.RegisterListener("TurnStarted", 1, "before", function(guid)
    if Osi.HasPassive(guid, STALKS) == 1 then openEyes(guid) end
end)
