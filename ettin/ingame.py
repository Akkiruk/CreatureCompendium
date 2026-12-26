# the ettin in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; feet = [sk.names.index(f'Toes_{s}') for s in 'LR']
he = g.Creature('ETTIN', sk, dict(head='Head_M')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye={}, Strand=dict(cut=True))

grumble = lambda t: ('mouth:Ogre_Voice_Loco_Walk_Generic', t); slam = lambda t: ('body:CrSpell_Impact_Slam', t); stomp = lambda t: ('body:CrSpell_Impact_Stomp', t)
c = g.Clips(np.load('game/anims.npz'), {})
c.usual(['argue', 'ear', 'itch', 'sniff', 'nap'], dict(hit='hit_right', initiative='roar'), dict(
    Idle=[grumble(1.), grumble(4.6)], Argue=[('mouth:Ogre_Voice_Antic', .5), ('mouth:Ogre_Voice_Antic', 2.6), grumble(4.5)], Ear=[('mouth:Ogre_Voice_Pain', 1.6)], Itch=[grumble(1.2)], Sniff=[('mouth:SkeletalHound_Voice_Idle_Random_Sniffing', .6)], Nap=[('mouth:Ogre_Voice_Snore', .4)],
    Ready=[grumble(.4)], Initiative=[('Vocal_Initiative', .5)], Die=[('Vocal_Death', .1), ('mouth:Ogre_Voice_Pain', 2.4), slam(4.6)]), feet=feet)
c.add('Hit_Left', 'hit_left', 0, None, ('Vocal_Pain', .04), keys=['REAC_Hit_L_01'])
c.blow('Fists', 'fists', .43, .8, more=[('left:Whoosh_Combat', .34), ('right:Whoosh_Combat', .7)])
c.blow('Grab_Slam', 'grab_slam', 1.2, start=.45, end=1.6, more=[('right:Movement_Character_Thrown_Pickup', .58), slam(1.2)])
c.blow('Stomp', 'stomp', .64, more=[stomp(.64)]); c.blow('Clap', 'clap', .46, more=[('right:CrSpell_Impact_Fist', .46)])
c.blow('Blame', 'blame', .45, start=.3, end=4.4, shout=0, more=[('mouth:Ogre_Voice_Antic', 1.2), ('mouth:Ogre_Voice_Attack', 2.8)])
c.fill(main='Fists')
he.spell(c, 'Fists', True); he.spell(c, 'Grab_Slam', True)
for k in ('Stomp', 'Clap', 'Blame'): he.spell(c, k)
he.moves(c.clips, c.slots, he.follow())

he.being('giant', 'giant', 'Giant', 6, dict(Target='Fists Grab', Shout='Stomp Argue', Zone='Clap'), 'GIANT', 'Ogre', stroll=1.07, run=4.04, radius=.8)
he.talks(); print(len(c.clips), 'moves'); he.save()
