# the umber hulk in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; ix = sk.names.index
he = g.Creature('UMBER_HULK', sk, dict(head='Head_M')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye={})

rock = lambda t, k='A': (f'body:Amb_PS_Dungeon_Rock_Fall_{k}', t); clack = lambda t: ('mouth:Hook_Horror_Clawed_Scuffs', t); dig = lambda t: ('body:DFLT_UTIL_Use_Dig_Impact', t); crunch = lambda t: ('mouth:Items_Objects_Destroy_Bones', t)
c = g.Clips(np.load('game/anims.npz'), {}); up = c.cut('dig_out', 1.4)
c.usual(['sharpen', 'chew', 'feel', 'rub'], dict(hidden=c.still('under', 1.6), hide='dig_in', unhide=up, spawn=up, initiative='gaze'), dict(
    Idle=[('mouth:Hook_Horror_Idle_Random_Peace', 3.)], Sharpen=[('right:Hook_Horror_Clawed_Hook', .8), ('left:Hook_Horror_Clawed_Hook', 2.2)], Chew=[crunch(1.4), clack(2.8), crunch(4.)], Feel=[('right:Hook_Horror_Clawed_Hook', 1.), ('right:Hook_Horror_Clawed_Hook', 2.4)], Rub=[rock(1.2, 'C')],
    Ready=[('mouth:Hook_Horror_Idle_Random_Combat', .3)], Hide=[dig(1.), dig(2.)], Unhide=[rock(.5)], Spawn=[rock(.4), dig(.9), rock(1.4, 'B'), ('Vocal_Shout', 3.2)], Initiative=[('Vocal_Initiative', .9)], Dodge=[('Vocal_Dodge', .05), clack(.1)],
    Die=[('Vocal_Death', .1), ('body:CrSpell_Impact_Slam', 3.6), rock(3.7, 'D')]), feet=(ix('Toes_L'), ix('Toes_R')))
c.add('Under', 'under', 0, None, 'loop')
c.blow('Swipe', 'swipe', .53, more=[('right:CrSpell_Cast_Claw', .42)]); c.blow('Swipe_Left', 'swipe_left', .5, more=[('left:CrSpell_Cast_Claw', .4)]); c.blow('Slam', 'slam', 1.17, more=[('body:CrSpell_Impact_ElementalEarth_Slam', 1.17)])
c.blow('Crush', 'crush', .9, 2.1, 2.92, start=.6, end=3.6, more=[clack(.7), crunch(2.1), crunch(2.92)]); c.blow('Gaze', 'gaze', 1., start=.75, end=3.4, shout=0, more=[('mouth:CrSpell_Cast_StunningGaze', .85)])
c.blow('Dig_In', 'dig_in', 3.7, start=.6, end=4.1, shout=0, more=[dig(.8), dig(1.6), rock(2.6, 'C')]); c.blow('Burst', up, .6, start=.3, end=2.9, shout=0, more=[rock(.4), ('body:CrSpell_Impact_BurrowBulette', .6), ('Vocal_Shout', 1.8)])
c.fill(main='Swipe')
for k in ('Swipe', 'Swipe_Left', 'Crush'): he.spell(c, k, True)
for k in ('Slam', 'Gaze', 'Dig_In', 'Burst'): he.spell(c, k)
he.pose(c, 'Hidden', 'Spawn', 'Under'); he.moves(c.clips, c.slots, he.follow())

he.being('hulk', 'monstrosity', 'Monstrosity', 6, dict(Target='Swipe Backswing Crush', Zone='Slam Gaze', Shout='Dig'), 'MONSTROSITY CANTSPEAK NO_POCKETS', 'Hook_Horror', stroll=.59, run=2.63, radius=.9, statuses=['COMPENDIUM_UMBER_HULK_FEELS'])
print(len(c.clips), 'moves'); he.save()
