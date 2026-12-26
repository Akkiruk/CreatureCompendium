# the yuan-ti in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']
he = g.Creature('YUAN_TI', sk, dict(head='Head_M')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye=dict(glow=.75))

hiss = lambda t: ('mouth:CrSpell_Cast_VenomousDischarge', t); slide = lambda t: ('body:Movement_Jump_Scuff', t)
c = g.Clips(np.load('game/anims.npz'), {}); ready = c.pose('ready')
c.usual(['bless', 'swallow', 'sashes'], dict(hidden=c.still('wake'), unhide='wake', initiative='hiss'), dict(
    Idle=[slide(3.)], Bless=[slide(.6)], Swallow=[('mouth:Cloaker_Consume', .8)], Ready=[slide(1.)], Walk=[slide(.2), slide(1.9)], Run=[slide(.1), slide(1.3)], Spawn=[slide(.5), hiss(2.)], Initiative=[('Vocal_Initiative', .3)],
    Die=[('Vocal_Death', .1), ('body:Movement_Bodyfall_Impact', 3.)]))
c.blow('Slash', 'slash', .53, more=[('right:Whoosh_Combat', .42)]); c.blow('Strike', 'strike', .82, more=[hiss(.5), ('mouth:CrSpell_Cast_Bite', .74)]); c.blow('Tail_Slap', 'tail_slap', .83, more=[('body:Red_Dragon_Foley_Tail_Swing', .6)])
c.blow('Constrict', 'constrict', 2.2, 3.1, 4.2, start=1.4, end=5., more=[slide(.8), ('body:CrSpell_Cast_Constrict', 1.9)]); c.blow('Spit', 'spit', .64, more=[hiss(.5)])
c.blow('Sway', c.after(ready, 'sway', 3.2, .4), 2., start=.4, end=2.4, shout=0, more=[hiss(.5)])      # it takes its time in the viewer, a fight doesn't
c.fill(main='Slash')
for k in ('Slash', 'Strike', 'Tail_Slap', 'Constrict'): he.spell(c, k, True)
he.spell(c, 'Spit'); he.spell(c, 'Sway'); he.moves(c.clips, c.slots, he.follow(), armed=[g.ARMED['sword']])

he.being('man', 'humanoid', 'Yuanti', 11, dict(Target='Slash Strike Constrict Tail_Slap Sway', Projectile='Spit'), 'HUMANOID MONSTER', 'Merregon', stroll=1.09, run=2.32, radius=.6, Equipment='EQP_Compendium_Yuan_Ti')
he.talks(); print(len(c.clips), 'moves'); he.save()
