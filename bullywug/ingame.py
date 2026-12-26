# the bullywug in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; ix = sk.names.index
he = g.Creature('BULLYWUG', sk, dict(head='Head_M')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye=dict(glow=.5))

frog = lambda t, n=1: (f'mouth:Frog_Idle_Random_Peace_0{n}', t); croak = lambda t: ('mouth:Amb_PS_Wildlife_Animals_Toad_A_MO', t); mud = lambda t: ('right:CrSpell_Impact_MudFling', t)
c = g.Clips(np.load('game/anims.npz'), {})
c.usual(['croak', 'scratch', 'mud', 'fly', 'bow'], dict(initiative='croak'), dict(
    Idle=[frog(1.2)], Croak=[croak(.8), croak(2.2)], Scratch=[frog(.6, 2)], Mud=[mud(1.), mud(2.6)], Fly=[frog(.4, 3), croak(2.)], Bow=[frog(1., 2)], Ready=[frog(.3, 2)], Initiative=[('Vocal_Initiative', .5)], Walk=[('body:Frog_LOCO_Walk', .1)],
    Die=[('Vocal_Death', .1), ('body:Movement_Bodyfall_Impact', 2.4), croak(5.6)]), feet=(ix('Toes_L'), ix('Toes_R')))
c.add('Swim', 'swim', 0, None, 'loop')
c.blow('Bite', 'bite', .47); c.blow('Slap', 'slap', .41); c.blow('Leap', 'leap', .5, start=.22, more=[('body:Frog_Foley_Attack', .2)])
c.blow('Spit', 'spit', .93, start=.7, more=[('mouth:CrSpell_Cast_MudFling', .85)]); c.blow('Command', 'command', .45, start=.2, end=1.6, shout=0, more=[('Vocal_Shout', .35), croak(1.42)])
c.fill([('LOCO_Swim', 'Swim')], 'Slap')
for k in ('Bite', 'Slap', 'Leap'): he.spell(c, k, True)
he.spell(c, 'Spit'); he.spell(c, 'Command'); he.moves(c.clips, c.slots, he.follow())

mine = dict(Target='Bite Slap Leap', Projectile='Spit'); both = dict(stroll=.48, run=3., radius=.4)
he.being('small', 'humanoid', 'Humanoid', 3, mine, 'HUMANOID MONSTER', 'Frog', **both)
he.being('small', 'humanoid', 'Humanoid', 4, {**mine, 'Shout': 'Command'}, 'HUMANOID MONSTER', 'Frog', name='Croaker', title='croaker', **both)
he.talks('', 'Croaker'); print(len(c.clips), 'moves'); he.save()
