# the gargoyle in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; feet = [sk.names.index(f'Toes_{s}') for s in 'LR']
eyes = g.Lamps(sk, 3); bones = g.Hung(sk, eyes.points); he = g.Creature('GARGOYLE', bones, dict(head='Head_M')); he.skeleton()
he.dress(do, Body={}, Head={}, Wing={}, Eye=dict(rough=.9), Lamp=dict(over='Eye', glow=3))

rock = lambda t, long='Short': (f'body:ElementalEarth_Foley_General_{long}', t); grit = lambda t: ('body:Amb_PS_Mineral_Rock_Debris_A', t); flap = lambda t: ('body:Deva_Foley_LOCO_Wings_Flap', t)
c = g.Clips(eyes.lit(np.load('game/anims.npz'), bones), {}); ready = c.pose('ready')
# roost, perch and the start of drop need a ledge under them, down here it sits still on the floor instead
c.usual(['dust', 'yawn', 'boo'], dict(hidden=c.still('idle'), spawn='wake', hide=c.ease(ready, c.pose('idle'), .6), unhide='wake'), dict(
    Idle=[rock(4.)], Dust=[grit(1.), grit(2.6)], Yawn=[('mouth:ElementalEarth_Voice_State_Start', .7)], Boo=[rock(.8), ('mouth:Kobold_Voice_Laughter', 2.1)], Ready=[('mouth:ElementalEarth_Voice_Idle_Random_Combat_01', .3)], Spawn=[grit(.2), rock(.9, 'Long'), ('Vocal_Shout', 1.8)],
    Hit=[('Vocal_Pain', .05), grit(.05)], Hit_Back=[('Vocal_Pain', .05), grit(.05)], Dodge=[rock(.1)], Die=[('Vocal_Death', .1), rock(1.6, 'Long'), ('body:Amb_PS_Dungeon_Rock_Fall_B', 2.4)]), feet=feet)
c.blow('Rend', 'rend', .36, .96, more=[('right:CrSpell_Cast_Claw', .28), ('left:CrSpell_Cast_Claw', .88)]); c.blow('Bite', 'bite', .62, start=.24)
c.blow('Drop', c.after(ready, 'drop', 1., .55), .84, start=.5, end=1.5, more=[flap(.1), ('body:CrSpell_Impact_Slam', .84), rock(.86, 'Medium')])      # up first, then down
c.blow('Mend', 'mend', 2., start=.5, end=3.1, shout=0, more=[rock(.45, 'Long'), grit(3.)])
c.fill(c.wings('takeoff', 1.8, 'fly', 'land'), 'Rend')
he.spell(c, 'Rend', True); he.spell(c, 'Bite', True); he.spell(c, 'Drop'); he.spell(c, 'Mend')
he.pose(c, 'Hidden', 'Spawn'); he.moves(c.clips, c.slots, he.follow())

he.being('big', 'monstrosity', 'Monstrosity', 5, dict(Target='Rend Bite', Shout='Drop Mend'), 'MONSTROSITY FLIES NO_POCKETS', 'ElementalEarth', also=['Projectile_Fly'], stroll=.74, run=2.58, radius=.6)
print(len(c.clips), 'moves'); he.save()
