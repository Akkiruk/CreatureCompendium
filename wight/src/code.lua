-- his dead soldiers get up again when he shouts at them, a spell can't do that to a whole room at once

local BOSS, MEN = "Compendium_Wight_Company", "Compendium_Wight_Thrall"

Talk(BOSS, {
    fight = { "@say_fight_1", "@say_fight_2", "@say_fight_3" },
    hurt = { "@say_hurt_1", "@say_hurt_2" },
    Shout_Compendium_Wight_Command = { "@say_order_1", "@say_order_2" },
})

Ext.Osiris.RegisterListener("Died", 1, "after", function(soldier)
    if Osi.HasPassive(soldier, MEN) == 0 then return end
    for _, wight in ipairs(Near(soldier, BOSS, 15)) do
        Osi.ApplyStatus(wight, "COMPENDIUM_WIGHT_FALLEN", -1, 1, wight)
    end
end)

Ext.Osiris.RegisterListener("UsingSpell", 5, "after", function(wight, spell)
    if spell ~= "Shout_Compendium_Wight_Command" then return end
    Ext.Timer.WaitFor(1400, function()
        for _, soldier in ipairs(Near(wight, MEN, 15, true)) do
            Osi.Resurrect(soldier)
            Osi.SetHitpointsPercentage(soldier, 50)
        end
    end)
end)
