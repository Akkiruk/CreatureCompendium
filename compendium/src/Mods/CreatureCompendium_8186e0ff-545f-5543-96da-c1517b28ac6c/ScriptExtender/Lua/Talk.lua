-- lines over their heads, one of them talks at a time. Talk says who has something to say and when:
-- fight, hurt, or the name of a spell they use or a status they get

local speakers = {}
local quietUntil = 0

function Say(lines, guid, pause)
    local now = Ext.Timer.MonotonicTime()
    if now < quietUntil or Osi.IsDead(guid) == 1 or Osi.HasActiveStatus(guid, "SILENCED") == 1 then return end
    quietUntil = now + (pause or 5000)
    Osi.QRY_StartDialog_Fixed(lines[math.random(#lines)], guid)
end

function Talk(passive, lines) speakers[passive] = lines end

-- everyone of a kind close by, by a passive they have
function Near(guid, passive, metres, dead)
    local found = {}
    for _, entity in ipairs(Ext.Entity.GetAllEntitiesWithComponent("ServerCharacter")) do
        local other = entity.Uuid.EntityUuid
        if Osi.HasPassive(other, passive) == 1 and Osi.IsDead(other) == (dead and 1 or 0)
            and (Osi.GetDistanceTo(guid, other) or 999) <= metres then
            found[#found + 1] = other
        end
    end
    return found
end

local function speak(guid, when)
    if Osi.IsCharacter(guid) == 0 then return end
    for passive, lines in pairs(speakers) do
        if lines[when] and Osi.HasPassive(guid, passive) == 1 then return Say(lines[when], guid) end
    end
end

Ext.Osiris.RegisterListener("EnteredCombat", 2, "after", function(guid) speak(guid, "fight") end)
Ext.Osiris.RegisterListener("UsingSpell", 5, "after", function(guid, spell) speak(guid, spell) end)
Ext.Osiris.RegisterListener("StatusApplied", 4, "after", function(guid, status)
    if status:find("^COMPENDIUM_") then speak(guid, status) end
end)
Ext.Osiris.RegisterListener("AttackedBy", 7, "after", function(guid, _, _, _, damage)
    if damage > 0 and math.random(4) == 1 then speak(guid, "hurt") end
end)
