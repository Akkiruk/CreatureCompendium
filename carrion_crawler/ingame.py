# the carrion crawler in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; at = lambda n: tuple(sk.REST[sk.names.index(n), :3, 3])
bones = g.Bones.of(sk, 1300, dict(Dummy_BodyFX=('Body', at('Body')), Dummy_ChestFX=('Fore4', at('Fore4')), Dummy_StatusFX=('Fore4', at('Fore4')), Dummy_MouthFX=('Jaw', at('Jaw')), Dummy_CastFX=('Jaw', at('Jaw')), Dummy_HeadFX=('Head', at('Head')),
    Dummy_R_HandFX=('TR2_12', at('TR2_12')), Dummy_L_HandFX=('TL2_12', at('TL2_12'))))
he = g.Creature('CARRION_CRAWLER', bones, dict(head='Head')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye=dict(glow=.55))

skitter = lambda t, k='Walk': (f'body:Spider_Giant_Locomotion_{k}', t); feeler = lambda t, side='right': (f'{side}:Dark_Vine_Tentacle_Foley_Antic', t); sting = lambda t, side='right': (f'{side}:CrSpell_Cast_Tentacle', t); chew = lambda t: ('mouth:Spider_Giant_Skill_UTIL_Eat', t); click = lambda t: ('mouth:Hook_Horror_Clawed_Scuffs', t)
c = g.Clips(np.load('game/anims.npz'), {}, bones.whole)
c.usual(['groom', 'measure', 'sigh', 'inspect', 'bow'], dict(hide='curl', unhide='uncurl', initiative='rear'), dict(
    Idle=[('mouth:Spider_Giant_Idle_Peace_01', 1.5)], Groom=[feeler(.6), click(1.8)], Measure=[feeler(.4), feeler(1.6, 'left')], Sigh=[('mouth:Spider_Giant_Idle_Peace_01', .8)], Inspect=[feeler(1.), click(3.2)], Bow=[click(.8)], Ready=[('mouth:Spider_Giant_Idle_Combat_01', .3)],
    Walk=[skitter(.1), skitter(2.8)], Run=[skitter(.05, 'Run'), skitter(1.5, 'Run')], Spawn=[('body:DFLT_UTIL_Use_Dig_Impact', .6), skitter(2.1, 'Run'), ('Vocal_Initiative', 3.)], Initiative=[('Vocal_Initiative', .4)], Die=[('Vocal_Death', .1), click(1.8), ('body:Movement_Bodyfall_Impact', 3.)]))
c.blow('Lash', 'lash', .62, end=1.5, more=[sting(.5)]); c.blow('Flurry', 'flurry', .5, start=.24, end=1.4, more=[sting(.3), sting(.55, 'left'), sting(.8), sting(1.05, 'left')]); c.blow('Bite', 'bite', .67, more=[('mouth:CrSpell_Cast_BiteTiny', .58)])
c.blow('Spit', 'spit', .62, more=[('mouth:Spider_Giant_Skill_Target_Spit_Antic', .3)]); c.blow('Eat', 'eat', 1.6, start=.5, end=4.8, shout=0, more=[chew(.9), chew(2.9)])
c.fill(main='Lash')
for k in ('Lash', 'Bite', 'Flurry', 'Spit', 'Eat'): he.spell(c, k)
he.moves(c.clips, c.slots)

he.being('low', 'monstrosity', 'Monstrosity', 7, dict(Target='Lash Bite Eat', Zone='Flurry', Projectile='Spit'), 'MONSTROSITY CANTSPEAK NO_POCKETS', 'Spider_Giant', stroll=.24, run=.74, radius=.8, statuses=['COMPENDIUM_CARRION_CRAWLER_SMELLS'])
print(len(c.clips), 'moves'); he.save()
