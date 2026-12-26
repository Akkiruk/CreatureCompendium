-- some of them hold still and pass for part of the cave, or look like somebody else, until you get close or see through it

local EVIL = "64321d50-d516-b1b2-cfac-2eb773de1ff6"

local function wake(guid, who)
    if Osi.HasActiveStatus(guid, "COMPENDIUM_LURKING") == 0 then return false end
    for _, status in pairs(Ext.Entity.Get(guid).StatusContainer.Statuses) do
        if status:find("^COMPENDIUM_.+_POSE$") or status:find("^COMPENDIUM_.+_MASK$") then Osi.RemoveStatus(guid, status) end
    end
    Osi.RemoveStatus(guid, "COMPENDIUM_LURKING")
    Osi.RemoveStatus(guid, "COMPENDIUM_LURKING_FAR")
    Osi.SetStoryDisplayName(guid, "")
    Osi.SetFaction(guid, EVIL)
    Osi.SetCanJoinCombat(guid, 1)
    if who then Osi.EnterCombat(guid, who) end
    -- the rest of the group stops pretending too
    for _, other in pairs(Ext.Vars.GetModVariables(ModuleUUID).Placed or {}) do
        if Osi.HasActiveStatus(other, "COMPENDIUM_LURKING") == 1 and (Osi.GetDistanceTo(guid, other) or 99) < 14 then wake(other, who) end
    end
    return true
end

Ext.Osiris.RegisterListener("StatusApplied", 4, "after", function(who, status, lurker)
    if status == "COMPENDIUM_SPOTTED" then
        wake(lurker)
    elseif status == "COMPENDIUM_CAUGHT" and wake(lurker, who) then
        Osi.ApplyStatus(who, "SURPRISED", 6, 1, lurker)
    end
end)
Ext.Osiris.RegisterListener("AttackedBy", 7, "after", function(guid, _, attacker)
    wake(guid, attacker)
end)
