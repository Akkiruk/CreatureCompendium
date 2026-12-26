-- the sabre-tooth sleeps until someone walks up to it, sneaking past works
Ext.Osiris.RegisterListener("StatusApplied", 4, "after", function(_, status, cat)
    if status ~= "COMPENDIUM_SABRE_HEARD" then return end
    Osi.RemoveStatus(cat, "SLEEPING")
    Osi.RemoveStatus(cat, "COMPENDIUM_SABRE_NAP")
end)
