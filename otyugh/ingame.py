# the otyugh in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; at = lambda n: tuple(sk.REST[sk.names.index(n), :3, 3])
# Jaw is the hinge, far back in the body, so sounds and spells get a spot between the lips
mouth = tuple(np.mean([at('LipUp_M'), at('LipLow_M')], 0))
bones = g.Bones.of(sk, 3500, dict(Dummy_BodyFX=('Body', at('Body')), Dummy_ChestFX=('Front', at('Front')), Dummy_StatusFX=('Body', at('Body')), Dummy_MouthFX=('Jaw', mouth), Dummy_CastFX=('Jaw', mouth),
    Dummy_HeadFX=('Leaf', at('Leaf')), Dummy_R_HandFX=('RopeR_24', at('RopeR_24')), Dummy_L_HandFX=('RopeL_24', at('RopeL_24'))))
he = g.Creature('OTYUGH', bones, dict(head='Front')); he.skeleton(); visual = he.visual
def roomy(key, *args, **more):
    # the box comes from the pose it was sculpted in, but the arms go up to 5 m and reach 3 m to the front
    if key == 'body': he.box = np.array([-5.3, -.3, -3.2]), np.array([5.3, 5., 4.3])
    visual(key, *args, **more)
he.visual = roomy
he.dress(do, Body={}, Head={}, Eye=dict(glow=1.1, rough=.07), Slime=dict(rough=.02, tint=(.8, .8, .8)))

grunt = lambda t, k='Peace_01': (f'mouth:Dark_Shambling_Mound_Voice_Random_Idle_{k}', t); rope = lambda t, side='right': (f'{side}:Dark_Vine_Tentacle_Foley_Antic', t); smack = lambda t, side='right': (f'{side}:CrSpell_Impact_Tentacle', t)
muck = lambda t, where='body': (f'{where}:CrSpell_Impact_MudFling', t); slam = lambda t, where='body': (f'{where}:CrSpell_Impact_Slam', t); chew = lambda t: ('mouth:Ettercap_CUST_Eating_Claws', t)
# with the parents, or the arms shrink to two thirds on the way from calm to ready
c = g.Clips(np.load('game/anims.npz'), {}, bones.whole, bones.parents); toes = [bones.names.index(f'Toes_{s}') for s in 'LRB']
# the game has room for three of the first five. The other two stay because their ids are out
c.usual(['taste', 'scratch', 'burp', 'sniff', 'pick', 'distracted', 'flail'], dict(hide='burrow', spawn='burst', unhide='burst', initiative='roar'), dict(
    Idle=[grunt(1.), rope(.5), rope(4.1)], Taste=[rope(.6, 'left'), muck(1.35, 'left'), chew(2.7), grunt(3.9)], Scratch=[rope(.5), rope(1.2), rope(2.4)], Burp=[('mouth:Brewer_State_Burp', 1.28)],
    Sniff=[rope(.4), ('mouth:SkeletalHound_Voice_Idle_Random_Sniffing', 1.2), grunt(3.05, 'Peace_03')], Pick=[rope(.6), chew(1.), chew(3.4), grunt(4.1, 'Peace_02')], Distracted=[grunt(.8, 'Combat_01'), muck(2.5, 'right'), muck(2.9, 'right')],
    Flail=[grunt(.2, 'Combat_02'), rope(.8), rope(1.3, 'left'), rope(1.8), rope(2.3, 'left')], Ready=[grunt(.3, 'Combat_01')], Walk=c.steps('walk', toes[2:]), Run=c.steps('run', toes[2:]), Dodge=[('Vocal_Dodge', .05), muck(.42)],
    Hide=[muck(.8), muck(1.9), muck(3.)], Unhide=[muck(.2), muck(.55)], Spawn=[muck(.1), muck(.55), ('Vocal_Initiative', .7), slam(.9)], Initiative=[('Vocal_Initiative', .6)], Die=[('Vocal_Death', .1), slam(1.7), slam(2.8), muck(2.9)]), feet=toes[:2])
c.blow('Slap', 'slap', .46, more=[rope(.2), smack(.46)]); c.blow('Double', 'double', .53, .87, end=1.35, more=[rope(.3), smack(.53), smack(.87, 'left'), slam(1.55, 'right')]); c.blow('Bite', 'bite', .72, more=[('mouth:CrSpell_Cast_Bite', .62)])
c.blow('Snatch', 'snatch', .8, start=.45, end=1.6, more=[('right:CrSpell_Cast_AdhesiveWhip', .6), chew(1.9)]); c.blow('Slam', 'slam', 1.4, start=.5, end=2.6, more=[smack(.66), slam(1.4, 'right'), slam(2.2, 'right')])
c.fill([('^IDLE_Random_Combat_02', 'Distracted'), ('Victory', 'Flail')], main='Slap')
for k in ('Scratch', 'Burp'): c.slots[k].append(c.slots['Taste'].pop())      # fill() takes all three for the first one, the spectator calls them all 01
for k in ('Double', 'Bite', 'Slam', 'Snatch'): he.spell(c, k)
he.pose(c, 'Hidden', 'Spawn'); he.moves(c.clips, c.slots)

he.being('beast', 'aberration', 'Aberration', 10, dict(Target='Double Bite Slam Snatch'), 'ABERRATION NO_POCKETS', 'Dark_Shambling_Mound', stroll=.482, run=2.26, radius=1.)
he.talks(); print({k: len(c.slots[k]) for k in ('Idle', 'Taste', 'Scratch', 'Burp', 'Growl', 'Distracted', 'Flail', 'Slap', 'Hidden')}); print(len(c.clips), 'moves'); he.save()
