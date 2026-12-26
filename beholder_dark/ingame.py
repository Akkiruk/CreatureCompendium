# the dark beholder in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; at = lambda n: tuple(sk.REST[sk.names.index(n), :3, 3]); eyes = g.Lamps(sk)
bones = g.Bones.of(sk, 3000, dict(Dummy_BodyFX=('Body', at('Body')), Dummy_ChestFX=('Body', at('Body')), Dummy_StatusFX=('Body', at('Body')), Dummy_MouthFX=('Jaw', at('Jaw')), Dummy_CastFX=('Eye', at('Eye')), Dummy_HeadFX=('Eye', at('Eye')),
    Dummy_R_HandFX=('EyeR1', at('EyeR1')), Dummy_L_HandFX=('EyeL1', at('EyeL1')), **eyes.points))
he = g.Creature('BEHOLDER_DARK', bones, dict(head='Eye')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye={}, Lamp=dict(over='Eye', glow=2.))

# never laughs or mutters, only wet and creaking
hum = lambda t, k='Walk': (f'body:Beholder_LOCO_{k}', t); creak = lambda t: ('body:Beholder_Foley_LOCO_Body', t); wet = lambda t: ('mouth:Mimic_Skill_Tongue_Antic', t); clack = lambda t: ('mouth:Hook_Horror_Clawed_Scuffs', t); zap = lambda t, side='right': (f'{side}:CrSpell_Cast_Spectator_ConfusionRay', t)
c = g.Clips(eyes.lit(np.load('game/anims.npz'), bones), {})
c.usual(['lick', 'bait', 'tilt', 'clicks', 'taste'], dict(initiative='threat'), dict(
    Idle=[wet(5.7)], Lick=[wet(1.5), wet(2.4)], Bait=[wet(1.4), creak(4.1), ('mouth:CrSpell_Cast_Bite', 4.27), wet(4.7)], Tilt=[creak(.5), creak(2.5)], Clicks=[clack(.2), clack(.85), clack(1.6)], Taste=[wet(1.4), wet(2.3)], Ready=[('mouth:Mimic_Idle_Combat_Random_01', .3)], Walk=[hum(0)], Run=[hum(0, 'Run')],
    Dodge=[('Vocal_Dodge', .05), creak(.05)], Spawn=[creak(.25), creak(1.), ('Vocal_Initiative', 2.1)], Hide=[creak(.1)], Unhide=[creak(.05)], Initiative=[('Vocal_Initiative', .35)], Die=[('Vocal_Death', .1), ('body:CrSpell_Impact_Slam', 2.3), ('body:Movement_Bodyfall_Impact', 2.3), wet(4.2)]))
c.add('Nap', 'nap', 0, None, 'loop')
for name, hit in dict(ray=.64, ray_death=1.18, ray_fear=.85, ray_sleep=.8, ray_stone=.62, ray_hold=.7, charm=1.08, drain=.75).items(): c.blow(name.title(), name, hit, end=hit + (1.6 if name == 'drain' else .6), shout=0, more=[zap(hit - .1, 'left' if name in ('ray_fear', 'charm', 'ray_hold') else 'right')])
c.blow('Volley', 'volley', .4, end=1.3, more=[zap(.3), zap(.56, 'left'), zap(.82)]); c.blow('Antimagic', 'antimagic', .8, start=.6, end=2.6, shout=0, more=[('Vocal_Shout', .5), ('mouth:CrSpell_Cast_StunningGaze', .7)])
c.blow('Reel', 'telekinesis', .6, end=2.5, shout=0, more=[zap(.5), ('mouth:CrSpell_Cast_Bite', 2.), wet(2.25)]); c.blow('Bite', 'bite', .5, more=[('mouth:CrSpell_Cast_Tongue', .1), ('mouth:CrSpell_Cast_Bite', .4)])
(shut, folds), (opens, burst) = c.get('hide'), c.get('unhide'); c.blow('Lights_Out', (np.r_[shut, shut[-1] + .3 + opens], np.concatenate([folds, burst])), 1.1, start=.1, end=1.9, shout=0, more=[creak(.15), ('Vocal_Shout', 1.5)])
c.fill([('STAT_Sleep.*Loop', 'Nap'), ('LOCO_(Fall|Thrown)', 'Ready')], 'Bite')
for k in 'Ray Ray_Death Ray_Fear Ray_Sleep Ray_Stone Ray_Hold Reel Charm Drain Volley Antimagic Bite Lights_Out'.split(): he.spell(c, k)
he.pose(c, 'Hidden', 'Spawn'); he.moves(c.clips, c.slots)

he.being('eye', 'floater', 'Aberration', 12, dict(Target='Ray Ray_Death Ray_Fear Ray_Sleep Ray_Stone Ray_Hold Reel Charm Drain Bite', Projectile='Volley', Zone='Antimagic'), 'ABERRATION FLIES OVER_CHASMS NO_POCKETS CANTSPEAK', 'Mimic', also=['Projectile_Jump_Spectator'], stroll=1.15, run=4.6, radius=1.3)
print(len(c.clips), 'moves'); he.save()
