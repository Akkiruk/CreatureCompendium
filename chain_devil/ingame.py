# the chain devil in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; feet = [sk.names.index(f'Toes_{s}') for s in 'LR']
he = g.Creature('CHAIN_DEVIL', sk, dict(head='Head_M')); he.skeleton()
he.dress(do, Body=dict(metal=True), Head={}, Eye=dict(glow=5, rough=.4), Chain=dict(metal=True))

rattle = lambda t, side='body': (f'{side}:Amb_PS_Dungeon_Chain_Ratteling', t); drop = lambda t, n='A', side='body': (f'{side}:Amb_PS_Dungeon_Chain_Drop_{n}', t); whip = lambda t, side='right': (f'{side}:CrSpell_Cast_CruelWhip', t)
c = g.Clips(np.load('game/anims.npz'), {})
c.usual(['count', 'listen', 'pet', 'scold'], dict(run='stride', initiative='feel'), dict(
    Idle=[rattle(1.), rattle(5.)], Count=[drop(.8, 'C'), drop(1.9, 'C'), drop(3., 'C')], Listen=[rattle(.3)], Pet=[rattle(.6, 'right')], Scold=[drop(.5, 'B'), ('mouth:Orthon_Voice_Combat_Bored', 1.6)], Ready=[('mouth:Orthon_Voice_Idle_RandomCombat', .3), rattle(1.)],
    Walk=[rattle(.1), rattle(1.2)], Run=[('body:Brewer_Movement_Chains', .1)], Dodge=[('Vocal_Dodge', .05), drop(.1, 'B')], Spawn=[drop(.4), rattle(1.4), ('Vocal_Shout', 3.2)], Initiative=[rattle(.4), ('Vocal_Initiative', 1.2)],
    Die=[('Vocal_Death', .1), drop(2.2), ('body:Movement_Bodyfall_Impact', 3.4), drop(3.8, 'B')]), feet=feet)
c.blow('Lash', 'lash', .43, more=[whip(.32)]); c.blow('Lash_Two', 'lash_two', .42, .68, more=[whip(.32, 'left'), whip(.58)])
c.blow('Drag', 'drag', .9, start=.6, end=2.5, more=[whip(.7), rattle(1.3, 'right'), ('body:ApostleOfMyrkul_Chains_Quick', 1.9)]); c.blow('Spin', 'spin', .5, start=.3, end=1.3, more=[('body:ApostleOfMyrkul_Chains_Quick', .3)])
c.blow('Mask', 'mask', 1.45, start=1.1, end=2.6, shout=0, more=[('mouth:Orthon_Voice_Combat_Laughter', 1.4)]); c.blow('Wall', 'wall', .7, start=.3, end=2.6, shout=0, more=[drop(.3), rattle(.6), drop(2.4, 'B')])
c.fill(main='Lash_Two')
for k in ('Lash_Two', 'Lash', 'Drag', 'Spin', 'Mask', 'Wall'): he.spell(c, k)
he.moves(c.clips, c.slots, he.follow())

he.being('big', 'devil', 'Devil', 11, dict(Target='Lash_Two Lash Drag', Shout='Spin Mask Wall'), 'DEVIL FIEND NO_POCKETS', 'Orthon', stroll=.89, run=1.78, radius=.6)
he.talks(); print(len(c.clips), 'moves'); he.save()
