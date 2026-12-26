# the rakshasa in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; ix = sk.names.index
he = g.Creature('RAKSHASA', sk, dict(head='Head_M')); he.skeleton(); he.dress(do, Body=dict(metal=True), Head={}, Eye=dict(glow=.25, rough=.08), Fur=dict(cut=True))

purr = lambda t, k='Peace_01': (f'mouth:SaberToothed_Tiger_Voice_Idle_Random_{k}', t); magic = lambda t, side='right': (f'{side}:CrSpell_Cast_MindScreech', t)
c = g.Clips(np.load('game/anims.npz'), {})
c.usual(['sleeve', 'laugh', 'sniff', 'talk', 'bow'], dict(spawn='unmask', initiative='laugh'), dict(
    Idle=[purr(3.)], Sleeve=[purr(2., 'Peace_02')], Laugh=[purr(.8, 'Peace_02')], Sniff=[('mouth:SkeletalHound_Voice_Idle_Random_Sniffing', .6)], Talk=[purr(1.), purr(4., 'Peace_02')], Ready=[purr(.4, 'Combat_01')], Spawn=[magic(2.6), ('Vocal_Shout', 2.95)],
    Initiative=[purr(.5, 'Combat_02')], Die=[('Vocal_Death', .1), ('body:Movement_Bodyfall_Impact', 3.6)]), feet=(ix('Toes_L'), ix('Toes_R')))
c.blow('Claw_Both', 'claw_both', .41, .57, more=[('right:CrSpell_Cast_Claw', .33), ('left:CrSpell_Cast_Claw', .5)]); c.blow('Claw', 'claw', .46, more=[('right:CrSpell_Cast_Claw', .38)])
c.blow('Curse_Big', 'curse_big', .92, start=.6, end=1.7, shout=0, more=[('Vocal_Shout', .7), magic(.8)]); c.blow('Charm', 'charm', 1.04, start=.5, end=2., shout=0, more=[purr(.5, 'Peace_02')])
c.blow('Illusion', 'illusion', .8, start=.5, end=1.5, shout=0, more=[magic(.6)]); c.blow('Vanish', 'vanish', .6, start=.35, end=1.5, shout=0, more=[magic(.4, 'left')])
c.fill(main='Claw_Both')
he.spell(c, 'Claw_Both', True); he.spell(c, 'Claw', True)
for k in ('Curse_Big', 'Charm', 'Illusion', 'Vanish'): he.spell(c, k)
he.moves(c.clips, c.slots, he.follow())

he.being('man', 'devil', 'Devil', 12, dict(Target='Claw_Both Claw Curse_Big Charm', Shout='Illusion Vanish'), 'DEVIL FIEND', 'SaberToothed_Tiger', stroll=.56, run=2.07, radius=.4)
he.talks(); print(len(c.clips), 'moves'); he.save()
