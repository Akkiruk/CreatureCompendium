# the game's flumph with moves of ours, theirs only knows how to blow up: python ingame.py
import sys, os
sys.path[:0] = [os.getcwd(), '../compendium/kit/engine']
import gamefiles as g, borrowed, anims
he = borrowed.creature('FLUMPH', anims.sk, 'c02f07cb-8d09-2b2d-0936-78465d106475')
wave = lambda t: ('body:Dark_Vine_Tentacle_Foley_Antic', t); toot = lambda n, t: (f'mouth:Comp_Frog_Idle_Random_Peace_0{n}', t)
c = g.Clips(anims.make(), {})
c.usual(['look', 'twirl'], {}, dict(
    Look=[toot(2, .6)], Twirl=[wave(.3), wave(2.2)], Ready=[wave(.2)], Hit=[('Vocal_Pain', .05)], Hit_Back=[('Vocal_Pain', .05)], Dodge=[('Vocal_Dodge', .05)], Hide=[wave(.1)], Unhide=[wave(.1)], Spawn=[wave(.2)], Initiative=[('Vocal_Initiative', .3)], Die=[('Vocal_Death', .1), ('body:Frog_Foley_Attack', 1.38)]))
c.attack('Lash', 'lash', .36, .75, ('Vocal_Attack', .25), wave(.05), ('React', .44), ('Cast', .5))
c.attack('Spray', 'spray', .55, 1.1, ('Vocal_Initiative', .1), ('React', .58), ('Cast', .64))
c.fill(main='Lash')
for k in ('Lash', 'Spray'): he.spell(c, k)
he.moves(c.clips, c.slots)

xml = open('../compendium/kit/larian/Flumph/look.xml', encoding='utf-8-sig').read(); RED = '0.6257198 0.33682096 0.090074815', '0.5176471 0.1764706 0.047058824', '0.21568628 0.039215688 0.03137255'; assert all(v in xml for v in RED)       # their four colour presets are empty, these three make the colour
like = dict(level=4, title='flumph', spells=['Target_Compendium_Flumph_Lash', 'Zone_Compendium_Flumph_Spray', 'Projectile_Jump_Spectator'], tags=['801bd716-0666-4dd5-b449-45ffa9a52a0f'], loot=['Compendium_Flumph'], stroll=1.1, run=4., AnubisConfigName='DefaultMonster', Archetype='melee', CanFight=True, IsLootable=True, CanClimbLadders=False)
voice = dict(Attack='Frog_Attack', Pain='Bat_Voice_Pain', Death='Flumph_Voice_Death', Dodge='Frog_Dodge', Initiative='Frog_Dazed')
for who, colours in dict(Pink=('.68 .30 .46', '.50 .11 .30', '.07 .08 .28'), Yellow=('.72 .56 .12', '.58 .38 .04', '.02 .20 .19'), Green=('.42 .56 .10', '.14 .36 .07', '.03 .13 .05'), Orange=RED).items():
    mine = xml
    for old, new in zip(RED, colours): mine = mine.replace(old, new)
    look = borrowed.looks(he, mine, who, ['86a487f1-a01b-fb1a-7bb5-3b4b63a56f82'], '45eac54f-550d-f947-afe3-b12d36fc03dd', he.skel)
    print('spawn', who, g.animal(f'Compendium_Flumph_{who}', 'fffe0ee1-5419-416a-8f8f-2dbaac79164e', 'Compendium_Flumph', CharacterVisualResourceID=look, **like, **{f'Vocal{k}ResourceID': g.sound(v) for k, v in voice.items()}))
print(len(c.clips), 'moves'); he.save()
