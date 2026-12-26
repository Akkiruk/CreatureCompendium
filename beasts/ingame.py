# animals whose bodies the game has but never puts anywhere: python ingame.py
import sys
sys.path.insert(0, '../compendium/kit/engine')
import gamefiles as g
CAT = ['Projectile_Pounce_Panther_Summon', 'Shout_Compendium_Panther_Prowl', 'Target_Bite_Panther', 'Target_JugularStrike_Panther_Gremishka', 'Projectile_Jump_Panther']
for name, parent, level, spells, more in (
    ('Compendium_Panther', 'abed309e-91fb-434b-b79b-3e15b61d19d7', 5, CAT, dict(title='panther', Archetype='melee', Icon='73bc3a3f-2c82-0919-4e33-0aa860030ed8-_(Icon_Panther)')),
    ('Compendium_Sabretooth', '00c5b55e-c9f8-4f2f-a223-c1f21c9f7878', 10, ['Target_Compendium_Sabre_Claws', 'Target_Bite_SaberTooth', 'Target_JugularStrike_Panther', 'Projectile_Jump_Panther'], dict(Archetype='melee')),
    ('Compendium_PolarBear', '7d3466c7-af68-48c2-a601-8c5e4d8af9ec', 5, ['Target_Multiattack_Bear', 'Target_Claws_Bear_Polar', 'Shout_Compendium_PolarBear_Roar'], dict(Scale=1.1)),
    ('Compendium_Badger', 'cf0e0508-7317-4838-b4ef-7ae26c9cf4f2', 3, ['Target_Multiattack_GiantBadger', 'Target_Bite_GiantBadger', 'Target_Claws_GiantBadger', 'Target_Burrow_GiantBadger'], {}),
    ('Compendium_DireRaven', 'd5676054-fe07-4c6d-8433-b79b33a80a89', 3, ['Target_Beak_Raven_Summon', 'Target_Compendium_Raven_Eyes', 'Projectile_Fly'], dict(Archetype='melee'))):
    print(name, g.animal(name, parent, name, level=level, spells=spells, **more))
