# the rust monster in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; at = lambda n: tuple(sk.REST[sk.names.index(n), :3, 3])
bones = g.Bones.of(sk, 1300, dict(Dummy_BodyFX=('Spine', at('Spine')), Dummy_ChestFX=('Chest', at('Chest')), Dummy_StatusFX=('Spine', at('Spine')), Dummy_MouthFX=('Jaw', at('Jaw')), Dummy_CastFX=('Jaw', at('Jaw')), Dummy_HeadFX=('Head', at('Head')),
    Dummy_R_HandFX=('FeelR_12', at('FeelR_12')), Dummy_L_HandFX=('FeelL_12', at('FeelL_12'))))
he = g.Creature('RUST_MONSTER', bones, dict(head='Head')); he.skeleton(); he.dress(do, Body=dict(metal=True), Head={}, Eye=dict(glow=.5, rough=.3))

chirp = lambda t, n=1: (f'mouth:Ettercap_Idle_Random_Peace_0{n}', t); munch = lambda t: ('mouth:Ettercap_CUST_Eating_Chewing_Loop_01', t); scrape = lambda t: ('mouth:Hook_Horror_Clawed_Scuffs', t); shell = lambda t: ('body:Amb_PS_Dungeon_Metal_Rattle', t)
foot = lambda *n: [bones.names.index(x) for x in n]; c = g.Clips(np.load('game/anims.npz'), {}, bones.whole)
c.usual(['scratch', 'clean', 'beg', 'munch'], dict(initiative='roar'), dict(
    Idle=[chirp(2.), scrape(5.5)], Scratch=[scrape(.4), scrape(1.2)], Clean=[chirp(1.), scrape(2.8)], Beg=[chirp(.6, 2), chirp(2.4, 3)], Munch=[scrape(.6), munch(1.6)], Ready=[('mouth:Ettercap_Idle_Random_Combat_01', .3)],
    Walk=c.steps('walk', foot('BackLToe', 'BackRToe')), Run=c.steps('run', foot('BackLToe', 'BackRToe')), Initiative=[('Vocal_Initiative', .4), shell(.6)], Die=[('Vocal_Death', .1), shell(2.6), ('body:Movement_Bodyfall_Impact', 2.6)]), feet=foot('FrontLToe', 'FrontRToe'))
c.add('Curled', 'curled', 0, None, 'loop'); c.add('Uncurl', 'uncurl', 0, None, shell(.3)); c.add('Eating', 'eat', 0, None, 'loop', munch(.9), munch(2.3))
c.blow('Lash', 'lash', .57, start=.3, end=1.2, more=[('right:Dark_Vine_Tentacle_Foley_Antic', .4), ('right:CrSpell_Impact_AcidicProjectile', .6)]); c.blow('Bite', 'bite', .36); c.blow('Pounce', 'pounce', .52, start=.28)
c.blow('Swat', 'swat', .55, more=[('body:Red_Dragon_Foley_Tail_Swing', .4)]); c.blow('Curl', 'curl', .5, start=.2, end=1., shout=0, more=[shell(.25)])
c.fill(main='Bite')
for k in ('Lash', 'Bite', 'Pounce', 'Swat', 'Curl'): he.spell(c, k, k in ('Lash', 'Bite'))
he.pose(c, 'Curled', 'Uncurl', 'Eating'); he.moves(c.clips, c.slots)

he.being('low', 'monstrosity', 'Monstrosity', 5, dict(Target='Lash Bite Pounce Swat', Shout='Curl'), 'MONSTROSITY CANTSPEAK NO_POCKETS', 'Ettercap', stroll=1.2, run=3.48, radius=.6)
print(len(c.clips), 'moves'); he.save()
