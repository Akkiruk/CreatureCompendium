# the troglodyte in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; feet = [sk.names.index(f'Toes_{s}') for s in 'LR']
he = g.Creature('TROGLODYTE', sk, dict(head='Head_M')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye=dict(glow=.75))

mutter = lambda t, n=1: (f'mouth:Meazel_Idle_Random_Peace_0{n}', t); claw = lambda t, side='right': (f'{side}:CrSpell_Cast_ClawTiny', t)
c = g.Clips(np.load('game/anims.npz'), {})
c.usual(['sniff', 'scratch', 'eat', 'cower'], dict(hide=c.cut('hide', 0, 1.5), hidden=c.still('hide', 1.5), unhide=c.cut('hide', 2.7), initiative='brave'), dict(      # hide has all three in one
    Idle=[mutter(1.5)], Sniff=[('mouth:SkeletalHound_Voice_Idle_Random_Sniffing', .5)], Scratch=[mutter(.8, 2)], Eat=[('mouth:Ettercap_CUST_Eating_Chewing_Loop_01', 1.2)], Cower=[mutter(.4, 3)], Ready=[('mouth:Meazel_Idle_Random_Combat_01', .2)],
    Initiative=[('Vocal_Initiative', .4)], Die=[('Vocal_Death', .1), ('body:Movement_Bodyfall_Impact', 2.)]), feet=feet)
c.blow('Frenzy', 'frenzy', .33, .53, .88, start=.18, more=[claw(.3), claw(.5, 'left')]); c.blow('Bite', 'bite', .38)
c.blow('Stench', 'stench', .7, start=.5, end=1.5, shout=0, more=[('body:CrSpell_Cast_SporeCloud', .55)]); c.blow('Call', 'call', .5, start=.3, end=1.4, shout=0, more=[('Vocal_Shout', .36), ('mouth:Meazel_Shout', 1.05)])
c.fill(main='Frenzy')
for k, near in (('Frenzy', True), ('Bite', True), ('Stench', False), ('Call', False)): he.spell(c, k, near)
he.moves(c.clips, c.slots, he.follow())

he.being('small', 'humanoid', 'Humanoid', 4, dict(Target='Frenzy Bite', Shout='Stench Call'), 'HUMANOID MONSTER', 'Meazel', stroll=.93, run=3.47, radius=.4)
print(len(c.clips), 'moves'); he.save()
