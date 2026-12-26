-- the patrol lets you off with a warning, until you step over the line or hit one of them.
-- while nobody bothers them they keep marching round their square

local EVIL = "64321d50-d516-b1b2-cfac-2eb773de1ff6"
local HALT = { "@say_halt_1", "@say_halt_2", "@say_halt_3" }
local LEAVE = { "@say_leave_1", "@say_leave_2" }
local FIGHT = { "@say_fight_1", "@say_fight_2", "@say_fight_3" }
local ORDER = { "@say_order_1", "@say_order_2" }

local lastWarned = -60000
local stopUntil = 0

local function say(lines, guid)
    Osi.QRY_StartDialog_Fixed(lines[math.random(#lines)], guid)
end

local function onGuard(guid)
    return Osi.HasActiveStatus(guid, "COMPENDIUM_MONODRONE_GUARD") == 1 and Osi.IsDead(guid) == 0
        and Osi.GetFaction(guid):sub(-36) ~= EVIL
end

local function patrol()
    local all = {}
    for name, guid in pairs(Ext.Vars.GetModVariables(ModuleUUID).Placed or {}) do
        if name:find("^monodrone_") and Osi.Exists(guid) == 1 and Osi.IsDead(guid) == 0 then
            all[#all + 1] = guid
        end
    end
    return all
end

local function attack(guid, enemy)
    say(FIGHT, guid)
    for _, other in ipairs(patrol()) do
        if onGuard(other) and Osi.GetDistanceTo(other, guid) < 25 then
            Osi.SetFaction(other, EVIL)
            Osi.RemoveStatus(other, "COMPENDIUM_MONODRONE_GUARD")
            Osi.RemoveStatus(other, "COMPENDIUM_MONODRONE_LINE")
            Osi.EnterCombat(other, enemy)
        end
    end
end

Ext.Osiris.RegisterListener("StatusApplied", 4, "after", function(who, status, drone)
    if status == "COMPENDIUM_MONODRONE_HALT" and onGuard(drone) then
        local now = Ext.Timer.MonotonicTime()
        stopUntil = now + 8000
        if now - lastWarned > 12000 then
            lastWarned = now
            for _, other in ipairs(patrol()) do Osi.SteerTo(other, who, 0) end
            say(HALT, drone)
        end
    elseif status == "COMPENDIUM_MONODRONE_CROSSED" and onGuard(drone) then
        attack(drone, who)
    end
end)

Ext.Osiris.RegisterListener("StatusRemoved", 4, "after", function(_, status, drone)
    if status == "COMPENDIUM_MONODRONE_HALT" and onGuard(drone)
        and Ext.Timer.MonotonicTime() - lastWarned > 4000 then
        say(LEAVE, drone)
    end
end)

Ext.Osiris.RegisterListener("AttackedBy", 7, "after", function(guid, _, attacker)
    if Osi.HasPassive(guid, "Compendium_Monodrone_Purpose") == 1 and onGuard(guid) then attack(guid, attacker) end
end)

Ext.Osiris.RegisterListener("UsingSpell", 5, "after", function(drone, spell)
    if spell == "Shout_Compendium_Monodrone_Order" then say(ORDER, drone) end
end)

-- everyone goes one corner further, all at the same moment
local corners = {}
for _, spot in ipairs(Ext.Require("Spots.lua")) do
    if spot.creature == "monodrone" then corners[#corners + 1] = spot end
end
local turn = 0

local function march()
    Ext.Timer.WaitFor(15000, march)
    local host = Osi.GetHostCharacter()
    if not host or Osi.GetRegion(host) ~= corners[1].level or Ext.Timer.MonotonicTime() < stopUntil then return end
    local placed = Ext.Vars.GetModVariables(ModuleUUID).Placed or {}
    turn = turn + 1
    for i, spot in ipairs(corners) do
        local guid = placed[spot.name]
        if guid and Osi.Exists(guid) == 1 and onGuard(guid) and Osi.GetDistanceTo(guid, host) < 60 then
            local goal = corners[(i + turn - 1) % #corners + 1]
            Osi.CharacterMoveToPosition(guid, goal.x, goal.y, goal.z, "Walking", "", 1)
        end
    end
end
Ext.Events.SessionLoaded:Subscribe(function() Ext.Timer.WaitFor(15000, march) end)
