# the aboleth in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; at = lambda n: tuple(sk.REST[sk.names.index(n), :3, 3])
bones = g.Bones.of(sk, 2200, dict(Dummy_BodyFX=('Body', at('Body')), Dummy_ChestFX=('Chest2', at('Chest2')), Dummy_StatusFX=('Chest2', at('Chest2')), Dummy_MouthFX=('Jaw', at('Jaw')), Dummy_CastFX=('Head', at('Eye2')), Dummy_HeadFX=('Head', at('Eye1')),
    Dummy_R_HandFX=('RopeUR_16', at('RopeUR_16')), Dummy_L_HandFX=('RopeUL_16', at('RopeUL_16'))))
he = g.Creature('ABOLETH', bones, dict(head='Head')); he.skeleton()
he.dress(do, Body={}, Head={}, Eye=dict(glow=.2, rough=.08), Slime=dict(rough=.02))

moan = lambda t, n=1: (f'mouth:Cloaker_Idle_Random_Peace_0{n}', t); wet = lambda t: ('body:ElementalWater_Foley_Dodge', t); rope = lambda t, side='right': (f'{side}:Giant_Vine_Tentacle_Foley_Antic', t); smack = lambda t, side='right': (f'{side}:CrSpell_Impact_Tentacle', t); slam = lambda t: ('body:CrSpell_Impact_Slam', t)
c = g.Clips(np.load('game/anims.npz'), {}, bones.whole); t, w = c.get('drag')
# out of the water it can only heave itself along, in a hurry it heaves faster
c.usual(['wipe', 'count', 'turn_away'], dict(walk='drag', run=(t / 2.5, w), hidden=c.still('sink', 9.), hide='sink', unhide='rise', spawn='rise', initiative='loom'), dict(
    Idle=[moan(2.)], Wipe=[wet(1.2)], Count=[moan(.8, 2)], Turn_Away=[moan(.6)], Ready=[('mouth:Cloaker_Idle_Random_Combat', .4)], Walk=[wet(.3)], Run=[wet(.1)], Dodge=[('Vocal_Dodge', .05), wet(.1)], Hide=[wet(.6), wet(2.2)], Unhide=[wet(.6), wet(3.4)],
    Spawn=[('body:ElementalWater_Foley_Spawn', .8), wet(3.4), ('Vocal_Initiative', 4.4)], Initiative=[('Vocal_Initiative', .8)], Die=[('Vocal_Death', .2), moan(3., 2), slam(6.2)]))
c.add('Swim', 'swim', 0, None, 'loop'); c.add('Swim_Fast', 'swim_fast', 0, None, 'loop'); c.add('Hover', 'hover', 0, None, 'loop')
c.blow('Triple', 'triple', .5, 1.04, 1.8, end=2.3, more=[rope(.3), smack(.5), smack(1.04, 'left'), rope(1.5), smack(1.8)]); c.blow('Slap', 'slap', .54, more=[rope(.34), smack(.54)]); c.blow('Bite', 'bite', .95, start=.6, more=[('mouth:CrSpell_Cast_Bite', .85)])
c.blow('Slam', 'slam', 1.3, start=.9, more=[rope(.6), slam(1.3)]); c.blow('Sweep', 'sweep', 1.2, start=.8, more=[rope(.7), ('body:Red_Dragon_Foley_Tail_Swing', .9)]); c.blow('Cloud', 'cloud', 1.05, start=.7, end=2.4, shout=0, more=[('body:CrSpell_Cast_SporeCloud', .95), wet(1.)])
c.blow('Enslave', 'enslave', 2.3, start=1.4, end=3.8, shout=0, more=[('mouth:Cloaker_Skill_Moan_Attack', 1.5), ('mouth:CrSpell_Cast_MindScreech', 2.1)]); c.blow('Drain', 'drain', 1.5, start=1.1, end=3.6, shout=0, more=[('mouth:Cloaker_Skill_Phantom_Antic', 1.), ('mouth:Cloaker_Consume', 1.6)])
c.fill([('LOCO_Swim', 'Swim'), ('LOCO_(Fall|Thrown).*Loop', 'Hover')], 'Slap')
for k in ('Triple', 'Slap', 'Bite', 'Slam', 'Sweep', 'Cloud', 'Enslave', 'Drain'): he.spell(c, k)
he.moves(c.clips, c.slots)

he.being('long', 'aberration', 'Aberration', 12, dict(Target='Triple Slap Bite Enslave Drain', Zone='Slam', Shout='Sweep Cloud'), 'ABERRATION NO_POCKETS', 'Cloaker', stroll=.33, run=1.5, radius=1.4)
he.talks(); print(len(c.clips), 'moves'); he.save()
