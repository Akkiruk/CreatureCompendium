-- opens its eyes like the purple one, and at half health it puts them all out once

local HUNTS = "Compendium_Beholder_Dark_Hunts"
local OUT = "COMPENDIUM_BEHOLDER_DARK_OUT"
local RAYS = { "DISINTEGRATE", "DEATH", "FEAR", "SLEEP", "STONE", "HOLD", "FLING", "CHARM", "DRAIN" }

Ext.Osiris.RegisterListener("TurnStarted", 1, "before", function(guid)
    if Osi.HasPassive(guid, HUNTS) ~= 1 then return end
    local hurt = Osi.GetHitpointsPercentage(guid) < 50
    Osi.ApplyStatus(guid, "COMPENDIUM_BEHOLDER_DARK_GAZE", 12, 1, guid)

    local left = { table.unpack(RAYS) }
    for _ = 1, hurt and 3 or 2 do
        Osi.ApplyStatus(guid, "COMPENDIUM_BEHOLDER_READY_" .. table.remove(left, math.random(#left)), 6, 1, guid)
    end

    if hurt and Osi.HasActiveStatus(guid, OUT) == 0 then
        Osi.ApplyStatus(guid, OUT, -1, 1, guid)
        Osi.UseSpell(guid, "Shout_Compendium_Beholder_Dark_Lights_Out", guid)
    end
end)
