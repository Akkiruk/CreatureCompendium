# the vrock in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; ix = sk.names.index
he = g.Creature('VROCK', sk, dict(head='Head_M')); he.skeleton()
he.dress(do, Body={}, Head={}, Eye=dict(glow=.2, rough=.12), Feather={})

squawk = lambda t, k='Peace': (f'mouth:GiantEagle_Idle_{k}_01', t); flap = lambda t: ('body:GiantEagle_Wings', t); talon = lambda t, side='right': (f'{side}:CrSpell_Cast_GiantEagle_Talons', t)
c = g.Clips(np.load('game/anims.npz'), {}); ready = c.pose('ready')
c.usual(['preen', 'treasure', 'squabble'], dict(initiative='screech'), dict(
    Idle=[squawk(4.)], Preen=[('mouth:GiantEagle_Special_PeckMeat', 1.2)], Treasure=[('right:Item_Objects_Coins_Pickup_Single', .8), squawk(3.)], Squabble=[squawk(.5), squawk(2.4)], Ready=[squawk(.3, 'Combat')], Dodge=[('Vocal_Dodge', .05), flap(.1)],
    Wake=[flap(1.)], Initiative=[('Vocal_Initiative', .85), flap(.6)], Die=[('Vocal_Death', .1), flap(.8), ('body:Movement_Bodyfall_Impact', 3.2)]), feet=(ix('Toes_L'), ix('Toes_R')))
c.blow('Flurry', 'flurry', .28, .49, .69, 1.02, start=.14, more=[talon(.2), talon(.42, 'left'), talon(.95)]); c.blow('Beak', 'beak', .55, more=[('mouth:CrSpell_Cast_BeakAttack', .46)])
c.blow('Screech', 'screech', .95, start=.7, end=2.4, shout=0, more=[('Vocal_Shout', .86)]); c.blow('Spores', 'spores', .9, start=.6, end=1.9, shout=0, more=[flap(.62), ('body:CrSpell_Cast_SporeCloud', .8), flap(1.2)])
c.blow('Dive', c.after(ready, 'dive', .3, .45), .9, start=.45, more=[flap(.1), talon(.8), ('body:CrSpell_Impact_Slam', .9)])
c.fill(c.wings('take_off', 1.35, 'fly', 'land'), 'Flurry')
for k in ('Flurry', 'Beak', 'Dive'): he.spell(c, k, k != 'Dive')
he.spell(c, 'Screech'); he.spell(c, 'Spores'); he.moves(c.clips, c.slots, he.follow())

he.being('big', 'demon', 'Demon', 8, dict(Target='Flurry Beak Dive', Shout='Screech Spores'), 'DEMON FIEND FLIES', 'GiantEagle', also=['Projectile_Fly'], stroll=.9, run=2.96, radius=.6)
he.talks(); print(len(c.clips), 'moves'); he.save()
