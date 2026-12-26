# the medusa in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; ix = sk.names.index
he = g.Creature('MEDUSA', sk, dict(head='Head_M')); he.skeleton(); he.dress(do, Body={}, Head={}, Robe={}, Eye=dict(glow=.75))

snakes = lambda t: ('mouth:CrSpell_Cast_VenomousDischarge', t); hum = lambda t, k='Peace': (f'mouth:Harpy_Idle_Random_{k}_01', t); stone = lambda t: ('right:Amb_PS_Mineral_Rock_Debris_A', t)
c = g.Clips(np.load('game/anims.npz'), {})
c.usual(['mirror', 'feed', 'talk'], dict(hidden=c.still('wake'), unhide='wake', hide=c.ease(c.pose('idle'), c.pose('wake'), .6), initiative='call'), dict(
    Idle=[hum(2.)], Mirror=[hum(3.4)], Feed=[('mouth:Rat_Pain', 1.), ('mouth:Ettercap_CUST_Eating_Chewing_Loop_01', 1.6)], Talk=[hum(1.), hum(4.)], Ready=[hum(.4, 'Combat')], Spawn=[stone(.4), stone(1.8), hum(3., 'Combat')], Initiative=[('Vocal_Initiative', 1.6)],
    Die=[('Vocal_Death', .1), ('body:Movement_Bodyfall_Impact', 4.4), ('body:Amb_PS_Mineral_Rock_Debris_A', 4.5)]), feet=(ix('Toes_L'), ix('Toes_R')))
c.blow('Slash', 'sword', .44, more=[('right:Whoosh_Combat', .34)]); c.blow('Arrow', 'bow', 2.02, start=1.6, end=2.4, shout=0, more=[('right:Merregon_Foley_Crossbow_Shoot', 2.)])
c.blow('Bite', 'bite', 1., start=.7, end=1.8, more=[snakes(.75)]); c.blow('Gaze', 'gaze', .78, start=.55, end=1.9, shout=0, more=[('mouth:CrSpell_Cast_StunningGaze', .6)])
c.blow('Gaze_Wide', 'gaze_wide', .95, start=.7, end=2.7, shout=0, more=[('Vocal_Shout', .7), ('mouth:CrSpell_Cast_StunningGaze', .8)]); c.blow('Call', 'call', 2.1, start=1.8, end=3., shout=0, more=[('Vocal_Shout', 1.9), stone(2.2)])
c.fill([('STAT_Blind', 'Dazed')], 'Slash')
he.spell(c, 'Slash', True); he.spell(c, 'Bite', True)
for k in ('Arrow', 'Gaze', 'Gaze_Wide', 'Call'): he.spell(c, k)
he.moves(c.clips, c.slots, he.follow(), armed=[g.ARMED['sword'], g.ARMED['bow']])

he.being('man', 'monstrosity', 'Monstrosity', 11, dict(Target='Slash Bite Gaze', Projectile='Arrow', Zone='Gaze_Wide', Shout='Call'), 'MONSTROSITY', 'Harpy', stroll=.61, run=1.88, radius=.4, Equipment='EQP_Compendium_Medusa')
he.talks(); print(len(c.clips), 'moves'); he.save()
