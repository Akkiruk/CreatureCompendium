# the basilisk in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; at = lambda n: tuple(sk.REST[sk.names.index(n), :3, 3])
eyes = g.Lamps(sk); bones = g.Bones.of(sk, 1000, dict(**eyes.points, Dummy_BodyFX=('Loin', at('Loin')), Dummy_ChestFX=('Chest', at('Chest')), Dummy_StatusFX=('Spine1', at('Spine1')), Dummy_MouthFX=('Jaw', at('Jaw')), Dummy_CastFX=('Head', at('Eye_R')), Dummy_HeadFX=('Head', at('Head')),
    Dummy_R_HandFX=('Foot_R1', at('Foot_R1')), Dummy_L_HandFX=('Foot_L1', at('Foot_L1'))))
he = g.Creature('BASILISK', bones, dict(head='Head')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye={}, Lamp=dict(over='Eye', glow=.95))

growl = lambda t: ('mouth:Dilophosaurus_Idle_Random_Peace', t); stone = lambda t: ('mouth:Amb_PS_Mineral_Rock_Debris_A', t); tail = lambda t: ('body:Red_Dragon_Foley_Tail_Swing', t)
c = g.Clips(eyes.lit(np.load('game/anims.npz'), bones), {}); toes = lambda n: [bones.names.index(f'Toes_{s}{n}') for s in 'LR']      # eight feet, two pairs are enough to hear
c.usual(['yawn', 'scratch', 'gnaw'], dict(initiative='hiss'), dict(
    Idle=[growl(3.)], Yawn=[('mouth:Dilophosaurus_State_Start', .8)], Scratch=[growl(.6)], Gnaw=[stone(1.2), stone(2.6), stone(4.4)], Ready=[('mouth:Dilophosaurus_Idle_Random_Combat', .3)], Walk=c.steps('walk', toes(3)), Run=c.steps('run', toes(3)),
    Initiative=[('mouth:Dilophosaurus_Skill_Shout', .7)], Die=[('Vocal_Death', .1), ('body:Movement_Bodyfall_Impact', 3.2), tail(3.8)]), feet=toes(1))
c.add('Lie_Down', 'bask', 0, 2.5); c.add('Lying', c.still('bask', 4.)); c.add('Wake', 'wake')
c.blow('Bite', 'bite', .57, end=1.2); c.blow('Bite_Hold', 'bite_hold', .57, 1.22, 2.12, end=3.1, more=[('mouth:Dilophosaurus_Skill_Bite', .5), ('body:Movement_Bodyfall_Impact', 1.5)]); c.blow('Sweep', 'sweep', .9, more=[tail(.6)])
c.blow('Gaze', 'gaze', .9, start=.65, end=2.9, shout=0, more=[('Vocal_Shout', .6), ('mouth:CrSpell_Cast_StunningGaze', .75)]); c.blow('Gaze_Quick', 'gaze_quick', .5, start=.3, end=.95, shout=0, more=[('mouth:CrSpell_Cast_StunningGaze', .35)])
c.fill([('STAT_Sleep.*Start', 'Lie_Down'), ('STAT_Sleep.*Loop', 'Lying'), ('STAT_Sleep.*End', 'Wake')], 'Bite')
for k in ('Bite', 'Bite_Hold', 'Gaze', 'Gaze_Quick', 'Sweep'): he.spell(c, k)
he.moves(c.clips, c.slots)

he.being('low', 'monstrosity', 'Monstrosity', 5, dict(Target='Bite Gnaw Glance', Zone='Gaze', Shout='Sweep'), 'MONSTROSITY CANTSPEAK NO_POCKETS', 'Dilophosaurus', stroll=.16, run=1.31, radius=.9)
print(len(c.clips), 'moves'); he.save()
