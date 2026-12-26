# the wight in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; ix = sk.names.index
eyes = g.Lamps(sk); hung = g.Hung(sk, eyes.points); he = g.Creature('WIGHT', hung, dict(head='Head_M')); he.skeleton()
he.dress(do, Body={}, Head={}, Eye=dict(rough=.3), Strand=dict(cut=True), Lamp=dict(over='Eye', glow=3.2))

bones = lambda t: ('body:Skeleton_Foley_Short_Movement_Generic', t); swing = lambda t: ('right:Whoosh_Combat', t); moan = ('mouth:Mummy_Voice_Idle_Random_Peace_01', .6)
c = g.Clips(eyes.lit(np.load('game/anims.npz'), hung), {})
c.usual(['listen', 'cuff', 'salute', 'inspect', 'turn'], dict(spawn='rise', initiative='command'), dict(
    Idle=[bones(3.)], Listen=[('mouth:Mummy_Voice_Idle_Random_Peace_01', 2.4)], Cuff=[bones(.6), bones(2.4)], Salute=[bones(.7)], Inspect=[moan], Turn=[bones(1.2)], Ready=[('mouth:Mummy_Voice_Idle_Random_Combat_01', .3)],
    Spawn=[bones(.3), bones(1.6), ('Vocal_Shout', 2.6)], Initiative=[('Vocal_Initiative', 1.2)], Die=[('Vocal_Death', .3), bones(4.8), ('body:Items_Objects_Destroy_Bones', 6.4)]), feet=(ix('Toes_L'), ix('Toes_R')))
c.blow('Slash', 'slash', .45, more=[swing(.36)]); c.blow('Thrust', 'thrust', .54, more=[swing(.45)])
c.blow('Bow', 'bow', 1.52, start=1.1, end=1.9, shout=0, more=[('right:Merregon_Foley_Crossbow_Load', .7), ('right:Merregon_Foley_Crossbow_Shoot', 1.5)])
c.blow('Drain', 'drain', .6, start=.35, end=2.1, more=[('right:Movement_Character_Thrown_Pickup', .47), ('mouth:Cloaker_Consume', .7)]); c.blow('Command', 'command', 1.42, start=1.1, end=2.2, shout=0, more=[('Vocal_Shout', 1.25)])
c.add('Parry', 'parry')
c.fill([('Parry|Block', 'Parry')], 'Slash')
for k in ('Slash', 'Thrust', 'Drain'): he.spell(c, k, True)
he.spell(c, 'Bow'); he.spell(c, 'Command'); he.moves(c.clips, c.slots, he.follow(), armed=[g.ARMED['sword'], g.ARMED['bow']])

he.being('man', 'undead', 'Undead', 7, dict(Target='Slash Thrust Drain', Projectile='Bow', Shout='Command'), 'UNDEAD', 'Mummy', stroll=.87, run=2.37, radius=.4, Equipment='EQP_Compendium_Wight')
g.animal('Compendium_Wight_Zombie', '5b2827cb-1cf9-4cd5-9b58-0f7eb4657f0c', 'Compendium_Wight_Zombie', 7, title='zombie', spells=['Target_Slam_Zombie'])
he.talks(); print(len(c.clips), 'moves'); he.save()
