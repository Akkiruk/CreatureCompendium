-- what they steal goes in their own pockets, so it comes back with the body

local THIEF = "Compendium_Kenku_Ambush"

Talk("Compendium_Kenku_Mimic", {
    fight = { "@say_fight_1", "@say_fight_2", "@say_fight_3" },
    Target_Compendium_Kenku_Voice = { "@say_voice_1", "@say_voice_2", "@say_voice_3" },
    Target_Compendium_Kenku_Steal = { "@say_steal_1", "@say_steal_2" },
})

Ext.Osiris.RegisterListener("EnteredCombat", 2, "after", function(kenku)
    if Osi.HasPassive(kenku, THIEF) == 1 then Osi.ApplyStatus(kenku, "COMPENDIUM_KENKU_EAGER", 6, 1, kenku) end
end)

Ext.Osiris.RegisterListener("StatusApplied", 4, "after", function(victim, status, kenku)
    if status ~= "COMPENDIUM_KENKU_ROBBED" then return end
    local loot = math.min(Osi.GetGold(victim) or 0, 60)
    if loot > 0 then
        Osi.AddGold(victim, -loot)
        Osi.AddGold(kenku, loot)
    end
end)
