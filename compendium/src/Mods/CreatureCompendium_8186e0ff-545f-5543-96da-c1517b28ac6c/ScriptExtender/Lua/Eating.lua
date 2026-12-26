-- the AI never looks at dead bodies, so the hungry ones get told when there's one close by

local EATERS = {
    Compendium_Troll = "Target_Compendium_Troll_Eat",
    Compendium_Carrion_Crawler = "Target_Compendium_Carrion_Crawler_Eat",
}
local UNDEAD, CONSTRUCT = "33c625aa-6982-4c27-904f-e47029a9b140", "22e5209c-eaeb-40dc-b6ef-a371794110c2"
local fed = {}

local function body(eater)
    local best, nearest
    for _, entity in ipairs(Ext.Entity.GetAllEntitiesWithComponent("ServerCharacter")) do
        local guid = entity.Uuid and entity.Uuid.EntityUuid
        if guid and Osi.IsDead(guid) == 1 and Osi.IsTagged(guid, UNDEAD) == 0 and Osi.IsTagged(guid, CONSTRUCT) == 0 then
            local far = Osi.GetDistanceTo(eater, guid) or 99
            if far < (nearest or 9) then best, nearest = guid, far end
        end
    end
    return best
end

Ext.Osiris.RegisterListener("TurnStarted", 1, "after", function(eater)
    local entity = Ext.Entity.Get(eater)
    local spell = entity and entity.Data and EATERS[entity.Data.StatsId]
    if not spell or Osi.GetHitpointsPercentage(eater) >= 60 then return end
    local fight = Osi.CombatGetGuidFor(eater)
    if not fight or fed[eater] == fight then return end
    local food = body(eater)
    if food then
        fed[eater] = fight
        Osi.UseSpell(eater, spell, food)
    end
end)
