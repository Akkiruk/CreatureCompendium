# the scarecrow in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; feet = [sk.names.index(f'Toes_{s}') for s in 'LR']
eyes = g.Lamps(sk); bones = g.Hung(sk, eyes.points); he = g.Creature('SCARECROW', bones, dict(head='Head_M')); he.skeleton()
he.dress(do, Body={}, Head={}, Eye=dict(rough=.7), Straw=dict(cut=True, tint=(.95, .86, .68)), Lamp=dict(over='Eye', glow=2.5))

wood = lambda t, k='Peace_01': (f'body:Wood_Woad_Idle_Random_{k}', t)
c = g.Clips(eyes.lit(np.load('game/anims.npz'), bones), {})      # there's no post in the game, so it doesn't hang as high
c.usual(['stuff', 'thread'], dict(hidden=c.grounded('post', feet), spawn=c.grounded('wake', feet), sneak='creep', initiative='laugh'), dict(
    Idle=[wood(5.)], Stuff=[wood(.6, 'Peace_02')], Thread=[wood(1.4, 'Peace_03')], Ready=[wood(.3, 'Combat')], Spawn=[wood(.5, 'Peace_02'), ('Vocal_Shout', 4.)], Initiative=[('mouth:Characters_Set_LaughterManiacal', .5)],
    Walk=[wood(.4, 'Peace_03')], Die=[('Vocal_Death', .1), ('body:Movement_Bodyfall_Impact', 2.9)]), feet=feet)
c.blow('Claws', 'claws', .32, .72); c.blow('Grab', 'grab', .8, start=.3, end=2., more=[('body:CrSpell_Cast_Claw', .36)])
c.blow('Glare', 'glare', .95, start=.8, end=2., shout=0, more=[('Vocal_Shout', .84)])
c.fill(main='Claws')
he.spell(c, 'Claws', True); he.spell(c, 'Grab', True); he.spell(c, 'Glare')
he.pose(c, 'Hidden', 'Spawn'); he.moves(c.clips, c.slots, he.follow())

he.being('man', 'construct', 'Construct', 3, dict(Target='Claws Glare Grab'), 'CONSTRUCT CANTSPEAK NO_POCKETS', 'Wood_Woad', stroll=.43, run=2.75, radius=.4)
print(len(c.clips), 'moves'); he.save()
