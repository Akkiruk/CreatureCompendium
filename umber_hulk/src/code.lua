-- after Dig In it goes under the floor to whoever is worst off and comes up there

local UNDER = "COMPENDIUM_UMBER_HULK_UNDER"

local function target(hulk)
    local best, lowest
    for _, row in ipairs(Osi.DB_Players:Get(nil)) do
        local who = row[1]
        if Osi.IsInCombat(who) == 1 and Osi.IsDead(who) == 0 and (Osi.GetDistanceTo(hulk, who) or 99) < 18 then
            local health = Osi.GetHitpointsPercentage(who)
            if not lowest or health < lowest then best, lowest = who, health end
        end
    end
    return best
end

Ext.Osiris.RegisterListener("TurnStarted", 1, "after", function(hulk)
    if Osi.HasActiveStatus(hulk, UNDER) == 0 then return end
    local prey = target(hulk)
    if prey then
        local x, y, z = Osi.GetPosition(prey)
        local fx, fy, fz = Osi.FindValidPosition(x, y, z, 3, hulk, 1)
        if fx then Osi.TeleportToPosition(hulk, fx, fy, fz, "", 0, 0, 0, 0, 1) end
    end
    Ext.Timer.WaitFor(300, function()
        Osi.RemoveStatus(hulk, UNDER)
        Osi.UseSpell(hulk, "Shout_Compendium_Umber_Hulk_Burst", hulk)
    end)
end)
