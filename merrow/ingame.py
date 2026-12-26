# the merrow in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']
he = g.Creature('MERROW', sk, dict(head='Head_M')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye=dict(glow=.7))

gurgle = lambda t, k='Peace': (f'mouth:Sahuagin_Voice_Idle_Random_{k}', t); drag = lambda t: ('body:Bulette_LOCO_Movement_Slow', t); wet = lambda t: ('body:ElementalWater_Foley_Dodge', t); smack = lambda t, side='right': (f'{side}:CrSpell_Impact_Claw', t)
c = g.Clips(np.load('game/anims.npz'), {})
c.usual(['count', 'itch', 'gulp', 'guard', 'dry'], dict(initiative='roar'), dict(
    Idle=[gurgle(2.)], Count=[('right:Item_Objects_Coins_Pickup_Normal', 1.4), gurgle(3.6)], Itch=[gurgle(.8)], Gulp=[wet(1.1), gurgle(1.9)], Guard=[drag(.4), gurgle(1.4)], Dry=[gurgle(1.6)], Ready=[gurgle(.4, 'Combat')], Walk=[drag(.2)], Run=[drag(.05)], Dodge=[('Vocal_Dodge', .05), drag(.1)],
    Spawn=[('body:ElementalWater_Foley_Spawn', 1.8), ('Vocal_Shout', 4.2)], Initiative=[('Vocal_Initiative', .55)], Die=[('Vocal_Death', .1), ('body:Movement_Bodyfall_Impact', 2.8), drag(4.6)]))
c.add('Swim', 'swim', 0, None, 'loop')
c.blow('Rend', 'rend', .54, .96, more=[('right:CrSpell_Cast_Claw', .44), ('left:CrSpell_Cast_Claw', .88)]); c.blow('Bite', 'bite', .33); c.blow('Pound', 'pound', .62, .95, 1.28, end=2.4, more=[smack(.64), smack(1.3), smack(2.1)])
c.blow('Sweep', 'sweep', .76, more=[drag(.4), ('body:Whoosh_Combat', .66)]); c.blow('Harpoon', 'harpoon', .76, end=2.6, more=[('right:Whoosh_Throw', .7), ('right:CrSpell_Cast_RetrievingShot', 1.2)])
c.fill([('LOCO_Swim', 'Swim')], 'Rend')
for k in ('Rend', 'Bite', 'Pound'): he.spell(c, k, True)
he.spell(c, 'Sweep'); he.spell(c, 'Harpoon'); he.moves(c.clips, c.slots, he.follow(), armed=[g.ARMED['trident'], g.ARMED['spear'], g.ARMED['dagger']])

he.being('big', 'monstrosity', 'Monstrosity', 10, dict(Target='Rend Bite Harpoon Pound', Zone='Sweep'), 'MONSTROSITY', 'Sahuagin', stroll=.61, run=2.03, radius=.7, Equipment='EQP_Compendium_Merrow')
print(len(c.clips), 'moves'); he.save()
