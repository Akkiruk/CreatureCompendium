# the otyugh in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; at = lambda n: tuple(sk.REST[sk.names.index(n), :3, 3])
bones = g.Bones.of(sk, 3300, dict(Dummy_BodyFX=('Body', at('Body')), Dummy_ChestFX=('Front', at('Front')), Dummy_StatusFX=('Body', at('Body')), Dummy_MouthFX=('Jaw', at('Jaw')), Dummy_CastFX=('Jaw', at('Jaw')),
    Dummy_HeadFX=('RopeE_16', at('Eye1')), Dummy_R_HandFX=('RopeR_16', at('RopeR_16')), Dummy_L_HandFX=('RopeL_16', at('RopeL_16'))))
he = g.Creature('OTYUGH', bones, dict(head='Front')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye=dict(glow=.4))

grunt = lambda t, k='Peace_01': (f'mouth:Dark_Shambling_Mound_Voice_Random_Idle_{k}', t); rope = lambda t, side='right': (f'{side}:Dark_Vine_Tentacle_Foley_Antic', t); muck = lambda t: ('body:CrSpell_Impact_MudFling', t); smack = lambda t, side='right': (f'{side}:CrSpell_Impact_Tentacle', t)
slam = lambda t: ('body:CrSpell_Impact_Slam', t); c = g.Clips(np.load('game/anims.npz'), {}, bones.whole); feet = [bones.names.index(f'Foot_{s}') for s in 'LR']
c.usual(['sniff', 'scratch', 'pick', 'burp'], dict(hide='burrow', spawn='burst', unhide='burst', initiative='roar'), dict(
    Idle=[grunt(1.), rope(5.)], Sniff=[rope(.4), ('mouth:SkeletalHound_Voice_Idle_Random_Sniffing', 1.4)], Scratch=[rope(.5), rope(2.4)], Pick=[rope(.6), ('mouth:Ettercap_CUST_Eating_Claws', 1.8), grunt(3.6, 'Peace_02')], Burp=[('mouth:Brewer_State_Burp', 1.6)], Ready=[grunt(.3, 'Combat_01')],
    Dodge=[('Vocal_Dodge', .05), muck(.4)], Hide=[muck(.8), muck(1.9)], Unhide=[muck(.2)], Spawn=[muck(.1), muck(.5), ('Vocal_Initiative', .7)], Initiative=[('Vocal_Initiative', .6)], Die=[('Vocal_Death', .1), slam(3.1), muck(3.2)]), feet=feet)
c.blow('Double', 'double', .53, .87, end=1.35, more=[rope(.3), smack(.53), smack(.87, 'left')]); c.blow('Bite', 'bite', .72, more=[('mouth:CrSpell_Cast_Bite', .62)])
c.blow('Snatch', 'snatch', .8, start=.45, end=1.6, more=[('right:CrSpell_Cast_AdhesiveWhip', .6)]); c.blow('Slam', 'slam', 1.4, start=.5, end=2.6, more=[slam(.66), slam(1.4), slam(2.2)])
c.fill(main='Double')
for k in ('Double', 'Bite', 'Slam', 'Snatch'): he.spell(c, k)
he.pose(c, 'Hidden', 'Spawn'); he.moves(c.clips, c.slots)

he.being('beast', 'aberration', 'Aberration', 10, dict(Target='Double Bite Slam Snatch'), 'ABERRATION NO_POCKETS', 'Dark_Shambling_Mound', stroll=.48, run=2.26, radius=1.)
he.talks(); print(len(c.clips), 'moves'); he.save()
