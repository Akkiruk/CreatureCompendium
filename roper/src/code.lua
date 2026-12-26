-- blades cut its ropes

Ext.Osiris.RegisterListener("AttackedBy", 7, "after", function(roper, _, _, kind, damage)
    if kind ~= "Slashing" or damage < 1 or Osi.HasPassive(roper, "Compendium_Roper_Ropes") == 0 then return end
    local cut = false
    for _, entity in ipairs(Ext.Entity.GetAllEntitiesWithComponent("ServerCharacter")) do
        local status = entity.ServerCharacter:GetStatus("COMPENDIUM_ROPER_STUCK")
        if status and status.CauseGUID == roper:sub(-36) then
            Osi.RemoveStatus(entity.Uuid.EntityUuid, "COMPENDIUM_ROPER_STUCK")
            cut = true
        end
    end
    if cut then Osi.ApplyStatus(roper, "COMPENDIUM_ROPER_CUT", -1, 1, roper) end
end)
