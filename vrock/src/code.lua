-- it can hear a purse from across the room

local GREED = "Compendium_Vrock_Greed"

Talk(GREED, { fight = { "@say_fight_1", "@say_fight_2", "@say_fight_3" }, hurt = { "@say_hurt_1", "@say_hurt_2" } })

Ext.Osiris.RegisterListener("TurnStarted", 1, "after", function(vrock)
    if Osi.HasPassive(vrock, GREED) == 0 then return end
    local richest, most = nil, 0
    for _, row in ipairs(Osi.DB_Players:Get(nil)) do
        local gold = Osi.IsInCombat(row[1]) == 1 and Osi.IsDead(row[1]) == 0 and Osi.GetGold(row[1]) or 0
        if gold > most then richest, most = row[1], gold end
    end
    if richest then Osi.ApplyStatus(richest, "COMPENDIUM_VROCK_WANTED", 6, 1, vrock) end
end)
