local BLOOD = "Compendium_Yuan_Ti_Blood"

Talk(BLOOD, {
    fight = { "@say_fight_1", "@say_fight_2", "@say_fight_3" },
    Target_Compendium_Yuan_Ti_Sway = { "@say_sway_1", "@say_sway_2" },
})

-- family gets a word of its own
local greeted = {}
Ext.Osiris.RegisterListener("EnteredCombat", 2, "before", function(snake, fight)
    if Osi.HasPassive(snake, BLOOD) == 0 or greeted[fight] then return end
    for _, row in ipairs(Osi.DB_Players:Get(nil)) do
        if (Osi.GetRace(row[1], 1) or ""):lower():find("yuan") and (Osi.GetDistanceTo(row[1], snake) or 99) < 30 then
            greeted[fight] = true
            Say({ "@say_cousin_1" }, snake)
            return
        end
    end
end)
