# the beholder in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; at = lambda n: tuple(sk.REST[sk.names.index(n), :3, 3]); eyes = g.Lamps(sk)
bones = g.Bones.of(sk, 3000, dict(Dummy_BodyFX=('Body', at('Body')), Dummy_ChestFX=('Body', at('Body')), Dummy_StatusFX=('Body', at('Body')), Dummy_MouthFX=('Jaw', at('Jaw')), Dummy_CastFX=('Eye', at('Eye')), Dummy_HeadFX=('Eye', at('Eye')),
    Dummy_R_HandFX=('EyeR1', at('EyeR1')), Dummy_L_HandFX=('EyeL1', at('EyeL1')), **eyes.points))        # its hands are eyes on stalks, that's where the rays come from
he = g.Creature('BEHOLDER', bones, dict(head='Eye')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye={}, Lamp=dict(over='Eye', glow=1.6))

hum = lambda t, k='Walk': (f'body:Beholder_LOCO_{k}', t); mutter = lambda t, k='Peace_01_02': (f'mouth:Beholder_Idle_Random_{k}', t); creak = lambda t: ('body:Beholder_Foley_LOCO_Body', t); zap = lambda t, side='right': (f'{side}:CrSpell_Cast_Spectator_ConfusionRay', t)
c = g.Clips(eyes.lit(np.load('game/anims.npz'), bones), {})
c.usual(['gloat', 'argue', 'count'], dict(initiative='gloat'), dict(
    Idle=[mutter(2.)], Gloat=[('mouth:Characters_Set_LaughterManiacal', 1.)], Argue=[mutter(.5, 'Peace_03'), creak(2.4)], Count=[mutter(.8), mutter(4., 'Peace_03')], Ready=[mutter(.4, 'Combat_01')], Walk=[hum(0)], Run=[hum(0, 'Run')], Dodge=[('Vocal_Dodge', .05), creak(.05)],
    Spawn=[hum(.3, 'Run'), ('Vocal_Initiative', 2.)], Hide=[creak(.1)], Unhide=[creak(.1)], Initiative=[('Vocal_Initiative', .6)], Die=[('Vocal_Death', .1), creak(1.4), ('body:CrSpell_Impact_Slam', 3.6), ('body:Movement_Bodyfall_Impact', 3.6)]))
c.add('Nap', 'nap', 0, None, 'loop')
for name, hit in dict(ray=.64, ray_death=1.18, ray_fear=.85, ray_sleep=.8, ray_stone=.62, ray_hold=.7, charm=1.08, drain=.75, telekinesis=.6).items(): c.blow(name.title(), name, hit, end=hit + (1.6 if name in ('drain', 'telekinesis') else .6), shout=0, more=[zap(hit - .1, 'left' if name in ('ray_fear', 'charm', 'ray_hold') else 'right')])
c.blow('Volley', 'volley', .4, end=1.3, more=[zap(.3), zap(.56, 'left'), zap(.82)]); c.blow('Antimagic', 'antimagic', .8, start=.6, end=2.6, shout=0, more=[('Vocal_Shout', .5), ('mouth:CrSpell_Cast_StunningGaze', .7)])
c.blow('Bite', 'bite', .5, more=[('mouth:CrSpell_Cast_Bite', .4)])
c.fill([('STAT_Sleep.*Loop', 'Nap'), ('LOCO_(Fall|Thrown)', 'Ready')], 'Bite')
for k in 'Ray Ray_Death Ray_Fear Ray_Sleep Ray_Stone Ray_Hold Telekinesis Charm Drain Volley Antimagic Bite'.split(): he.spell(c, k)
he.moves(c.clips, c.slots)

he.being('eye', 'floater', 'Aberration', 12, dict(Target='Ray Ray_Death Ray_Fear Ray_Sleep Ray_Stone Ray_Hold Telekinesis Charm Drain Bite', Projectile='Volley', Zone='Antimagic'), 'ABERRATION FLIES OVER_CHASMS NO_POCKETS', 'Beholder', also=['Projectile_Jump_Spectator'], stroll=1.15, run=4.6, radius=1.3)
he.talks(); print(len(c.clips), 'moves'); he.save()
