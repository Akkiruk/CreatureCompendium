# the gibbering mouther in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; at = lambda n: tuple(sk.REST[sk.names.index(n), :3, 3])
bones = g.Bones.of(sk, 1450, dict(Dummy_BodyFX=('Core2', at('Core2')), Dummy_ChestFX=('Core3', at('Core3')), Dummy_StatusFX=('Core3', at('Core3')), Dummy_MouthFX=('Mouth0', at('Mouth0')), Dummy_CastFX=('Mouth0', at('Mouth0')), Dummy_HeadFX=('Core5', at('Core5')),
    Dummy_R_HandFX=('Core4', at('Core4')), Dummy_L_HandFX=('Core4', at('Core4'))))
he = g.Creature('GIBBERING_MOUTHER', bones, dict(head='Dummy_HeadFX')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye={}, Slime=dict(rough=.05))

# lots of mouths, so lots of voices: people's, a frog's, a rat's
wet = lambda t, k='Antic': (f'body:Ooze_{k}', t); talk = lambda *t: [(f'mouth:{who}', s) for who, s in zip(('Thrall_Pain', 'Kobold_Voice_Idle', 'Thrall_Dodge', 'Frog_Idle_Random_Peace_02', 'Meazel_Idle_Random_Peace_02', 'Rat_Idle_Peace_01'), t)]; chew = lambda t: ('mouth:Ettercap_CUST_Eating_Chewing_Loop_01', t)
c = g.Clips(np.load('game/anims.npz'), {}, bones.whole, bones.parents)
c.usual(['argue', 'chew', 'peer', 'face', 'swallow_eye', 'sink'], dict(spawn='arrive', unhide='arrive', initiative='gibber'), dict(
    Idle=talk(.6, 3.1, 5.6), Argue=talk(.3, 1.1, 2., 2.8, 3.7), Chew=[chew(.6), chew(2.6)], Peer=[wet(.8), *talk(3.)], Face=[wet(.6), ('mouth:Thrall_Attack', 2.6)], Swallow_Eye=[('mouth:Cloaker_Consume', 1.4)], Sink=[wet(.8), *talk(2., 3.2)], Ready=talk(.2, 1.1),
    Walk=[wet(.2)], Run=[wet(.1)], Hide=[wet(.2)], Unhide=[wet(.3), ('mouth:Thrall_Attack', 2.4)], Spawn=[wet(.3), *talk(1.2, 1.9), ('Vocal_Initiative', 2.6)], Initiative=talk(.6, .9, 1.4, 1.9, 2.4), Hit=[('Vocal_Pain', .04), ('mouth:Thrall_Pain', .12)], Hit_Back=[('Vocal_Pain', .04), ('mouth:Thrall_Pain', .2)],
    Die=[('Vocal_Death', .1), ('mouth:Thrall_Death', .5), wet(3.)]))
c.blow('Flurry', 'flurry', .46, .84, 1.2, 1.6, more=[('mouth:CrSpell_Cast_Bite', x - .08) for x in (.46, .84, 1.2, 1.6)]); c.blow('Swing', 'swing', .87, more=[wet(.5), ('mouth:CrSpell_Cast_Bite', .8)]); c.blow('Bite', 'bite', .66)
c.blow('Engulf', 'engulf', .98, start=.6, end=2.6, more=[wet(.6), ('mouth:Cloaker_Consume', 1.1)]); c.blow('Spit', 'spit', .98, start=.7, more=[('mouth:CrSpell_Cast_AcidicProjectile', .86)])
c.blow('Gibber', 'gibber', .9, start=.55, end=3.2, shout=0, more=talk(.6, .8, 1.2, 1.6, 2., 2.5) + [('mouth:Thrall_Attack', .9)])
c.fill(main='Bite')
for k in ('Flurry', 'Swing', 'Engulf', 'Spit', 'Gibber'): he.spell(c, k)
he.pose(c, 'Hidden', 'Spawn'); he.moves(c.clips, c.slots)

he.being('heap', 'aberration', 'Aberration', 7, dict(Target='Flurry Swing Engulf', Shout='Gibber', Projectile='Spit'), 'ABERRATION NO_POCKETS', 'Ooze', stroll=.3, run=1., radius=.8, statuses=['COMPENDIUM_GIBBERING_MOUTHER_SOFT'])
he.talks(); print(len(c.clips), 'moves'); he.save()
