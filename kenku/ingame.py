# the kenku in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; feet = [sk.names.index(f'Toes_{s}') for s in 'LR']
he = g.Creature('KENKU', sk, dict(head='Head_M')); he.skeleton(); he.dress(do, Body={}, Head=dict(metal=True), Eye=dict(glow=.35))

caw = lambda t, k='Peace': (f'mouth:Raven_Idle_Random_{k}_01', t); ruffle = lambda t: ('body:Raven_Wings', t); coin = lambda t: ('right:Item_Objects_Coins_Pickup_Single', t)
c = g.Clips(np.load('game/anims.npz'), {})
c.usual(['count', 'preen', 'listen', 'shake', 'voices'], dict(initiative='caw'), dict(
    Idle=[caw(3.)], Count=[coin(.7), coin(1.8), coin(2.9)], Preen=[ruffle(.8)], Listen=[caw(2.6)], Shake=[ruffle(.2)], Voices=[('mouth:Kobold_Voice_Laughter', .5), ('mouth:Frog_Idle_Random_Peace_01', 2.4), caw(4.)], Ready=[caw(.3, 'Combat')],
    Hide=[ruffle(.1)], Unhide=[ruffle(.1)], Initiative=[('Vocal_Initiative', .4)], Die=[('Vocal_Death', .1), ('body:Movement_Bodyfall_Impact', 2.2)]), feet=feet)
# the mimic move is a voice first and two stabs after it, those are two different attacks here
c.blow('Stab', c.cut('mimic', .6), .3, .57, more=[('right:Whoosh_Combat', .22), ('right:Whoosh_Combat', .5)])
t, w = c.cut('mimic', 0, .6); late, rest = c.ease(w[-1], c.pose('ready'), .5); c.blow('Voice', (np.r_[t, t[-1] + late[1:]], np.concatenate([w, rest[1:]])), .4, start=.12, end=.7, shout=0)
c.blow('Peck', 'peck', .37, more=[('mouth:CrSpell_Cast_BeakAttack', .28)]); c.blow('Steal', 'steal', .63, more=[coin(.68)])
c.blow('Shoot', 'shoot', 1.24, start=.9, end=1.6, shout=0, more=[('right:Merregon_Foley_Crossbow_Shoot', 1.22)]); c.blow('Caw', 'caw', .45, start=.3, end=1.6, shout=0, more=[('Vocal_Shout', .4), caw(.8, 'Combat'), caw(1.15, 'Combat')])
c.fill(main='Stab')
for k in ('Stab', 'Peck', 'Steal'): he.spell(c, k, True)
for k in ('Voice', 'Shoot', 'Caw'): he.spell(c, k)
he.moves(c.clips, c.slots, he.follow(), armed=[g.ARMED['dagger'], g.ARMED['bow']])

he.being('small', 'humanoid', 'Humanoid', 9, dict(Target='Stab Voice Peck Steal', Projectile='Shoot', Shout='Caw'), 'HUMANOID MONSTER', 'Raven', stroll=.76, run=3.09, radius=.35, Equipment='EQP_Compendium_Kenku')
he.talks(); print(len(c.clips), 'moves'); he.save()
