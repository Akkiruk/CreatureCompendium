# the troll in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; feet = [sk.names.index(f'Toes_{s}') for s in 'LR']
he = g.Creature('TROLL', sk, dict(head='Head_M')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye=dict(glow=.7))

snort = lambda t, k='RandomPeace': (f'mouth:FleshGolem_Voice_{k}', t); chew = lambda t: ('mouth:Ettercap_CUST_Eating_Chewing_Loop_01', t); claw = lambda t, side='right': (f'{side}:CrSpell_Cast_Claw', t)
c = g.Clips(np.load('game/anims.npz'), {})
c.usual(['scratch', 'nose', 'pick', 'sniff'], dict(initiative='scream'), dict(
    Idle=[snort(2.)], Scratch=[snort(.8)], Nose=[snort(.4), ('mouth:FleshGolem_Voice_Antic', 1.7)], Pick=[('mouth:Ettercap_CUST_Eating_Claws', 1.)], Sniff=[('mouth:SkeletalHound_Voice_Idle_Random_Sniffing', .5)], Ready=[snort(.3, 'RandomCombat')],
    Initiative=[('Vocal_Initiative', .45)], Die=[('Vocal_Death', .1), ('body:Movement_Bodyfall_Impact', 3.1), ('body:CrSpell_Impact_Slam', 3.1)]), feet=feet)
c.add('Lies', 'dead', 0, None, 'loop'); c.add('Rise', 'rise', 0, None, snort(.6, 'Start'), ('Vocal_Shout', 3.4))        # down, not dead, the flesh knits itself together again
c.blow('Rend', 'rend', .37, .65, more=[claw(.3), claw(.58, 'left')]); c.blow('Bite', 'bite', .34, end=1.5, more=[chew(.6)]); c.blow('Slam', 'slam', .66, more=[('body:CrSpell_Impact_Slam', .66)])
c.blow('Eat', 'eat', 1.6, start=.5, end=4.6, shout=0, more=[chew(1.1), chew(2.7)])
c.fill(main='Rend')
for k in ('Rend', 'Bite'): he.spell(c, k, True)
he.spell(c, 'Slam'); he.spell(c, 'Eat')
he.pose(c, 'Lies', 'Rise'); he.moves(c.clips, c.slots, he.follow())

he.being('giant', 'giant', 'Giant', 6, dict(Target='Rend Bite Eat', Zone='Slam'), 'GIANT TROLL MONSTER', 'FleshGolem', stroll=1.12, run=4.2, radius=.7, statuses=['COMPENDIUM_TROLL_REGROWING', 'COMPENDIUM_TROLL_NOT_DEAD'])
print(len(c.clips), 'moves'); he.save()
