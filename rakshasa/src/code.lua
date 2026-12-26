local HIDE = "Compendium_Rakshasa_Hide"

Talk(HIDE, {
    fight = { "@say_fight_1", "@say_fight_2", "@say_fight_3" },
    hurt = { "@say_hurt_1", "@say_hurt_2" },
    Target_Compendium_Rakshasa_Charm = { "@say_charm_1", "@say_charm_2" },
    Shout_Compendium_Rakshasa_Vanish = { "@say_vanish_1", "@say_vanish_2" },
})

-- plays the friendly host until somebody comes close enough
Ext.Osiris.RegisterListener("StatusApplied", 4, "after", function(_, status, host)
    if status == "COMPENDIUM_RAKSHASA_GUEST" and Osi.HasActiveStatus(host, "COMPENDIUM_LURKING") == 1 then
        Say({ "@say_greet_1", "@say_greet_2" }, host, 15000)
    end
end)
