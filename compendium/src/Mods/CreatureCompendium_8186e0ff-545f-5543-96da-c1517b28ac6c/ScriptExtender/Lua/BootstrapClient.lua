Ext.Require("Leave.lua")

Ext.Events.SessionLoaded:Subscribe(function()
    if not MCM or not MCM.EventButton then return end
    local function say(words, good)
        -- it doesn't wrap by itself
        MCM.EventButton.ShowFeedback({ buttonId = "take_out", message = words:gsub("([.,]) ", "%1\n"), feedbackType = good and "success" or "error", durationInMs = 60000 })
    end
    MCM.EventButton.RegisterCallback("take_out", function()
        if tostring(Ext.Utils.GetGameState()) ~= "Running" then return say("Load the save you want to clean first.") end
        Leave:RequestToServer({}, function(reply) say(reply.said, reply.done) end)
    end)
end)
