# the wererat in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; ix = sk.names.index
eyes = g.Lamps(sk); bones = g.Hung(sk, eyes.points); he = g.Creature('WERERAT', bones, dict(head='Head_M')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye=dict(rough=.08), Lamp=dict(over='Eye', glow=.7))

squeak = lambda t: ('mouth:Rat_Idle_Peace_01', t); gnaw = lambda t: ('mouth:Rat_CUST_Eating_Chewing_Loop_01', t); sniff = ('mouth:SkeletalHound_Voice_Idle_Random_Sniffing', .4)
c = g.Clips(eyes.lit(np.load('game/anims.npz'), bones), {})
c.usual(['wash', 'find', 'scratch', 'chase', 'smell'], dict(initiative='squeal'), dict(
    Idle=[sniff], Wash=[squeak(1.)], Find=[squeak(.6), ('right:Item_Objects_Coins_Pickup_Single', 2.)], Scratch=[squeak(.5)], Chase=[squeak(.4), squeak(2.6)], Smell=[sniff], Ready=[('mouth:Kobold_Voice_Angry', .3)],
    Spawn=[('mouth:Werewolf_Spawn', .3)], Initiative=[('Vocal_Initiative', .45)], Die=[('Vocal_Death', .1), ('body:Movement_Bodyfall_Impact', 2.3)]), feet=(ix('Toes_L'), ix('Toes_R')))
c.add('Gnaw', 'gnaw', 0, None, 'loop', gnaw(.4))
c.blow('Slash', 'slash', .29, start=.14, more=[('right:Whoosh_Combat', .2)]); c.blow('Bite', 'bite', .46, more=[('mouth:CrSpell_Cast_Rat_Bite', .38)]); c.blow('Leap', 'leap', .64, start=.3, more=[('mouth:CrSpell_Cast_Rat_Bite', .58)])
c.blow('Slip', 'slip', .4, start=.1, end=1., shout=0, more=[squeak(.12)]); c.blow('Squeal', 'squeal', .5, start=.35, end=1.8, shout=0, more=[('Vocal_Shout', .45), squeak(1.3)])
c.fill([('CUST.*Eat', 'Gnaw')], 'Slash')
for k in ('Slash', 'Bite', 'Leap'): he.spell(c, k, True)
he.spell(c, 'Slip'); he.spell(c, 'Squeal'); he.moves(c.clips, c.slots, he.follow(), armed=[g.ARMED['dagger'], g.ARMED['sword']])

he.being('man', 'humanoid', 'Humanoid', 10, dict(Target='Slash Bite Leap', Shout='Slip Squeal'), 'HUMANOID MONSTER', g.speak('Kobold') | dict(Pain='Rat_Pain', Death='Rat_Death', Dodge='Rat_Dodge'), stroll=.9, run=5.03, radius=.4, statuses=['COMPENDIUM_WERERAT_BACKUP'], Equipment='EQP_Compendium_Wererat')
he.talks(); print(len(c.clips), 'moves'); he.save()
