# the basilisk in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
from types import SimpleNamespace
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; at = lambda n: tuple(sk.REST[sk.names.index(n), :3, 3])
eyes = g.Lamps.__new__(g.Lamps)
try: eyes.__init__(sk)
except AssertionError as too_much: print(too_much, '- the rim, thin() below puts that under the eyeball')

# 226 bones, the points and two lamps make 242 and the game stops at 240. These two thorns move within half a mm of their neighbours, so they go along with them
thorns = dict(Mane81='Mane79', Mane29='Mane12'); keep = [i for i, n in enumerate(sk.names) if n not in thorns]; names = [sk.names[i] for i in keep]
fewer = SimpleNamespace(names=names, parents=[names.index(sk.names[sk.parents[i]]) if sk.parents[i] >= 0 else -1 for i in keep], REST=sk.REST[keep])
bones = g.Bones.of(fewer, 1700, dict(**eyes.points, Dummy_BodyFX=('Loin', at('Loin')), Dummy_ChestFX=('Chest', at('Chest')), Dummy_StatusFX=('Spine1', at('Spine1')), Dummy_MouthFX=('Jaw', at('Jaw')), Dummy_CastFX=('Head', tuple(sk.EYES['R'] + sk.EYE_R * sk.LOOKS['R'])), Dummy_HeadFX=('Head', at('Head')),
    Dummy_R_HandFX=('Foot_R1', at('Foot_R1')), Dummy_L_HandFX=('Foot_L1', at('Foot_L1'))))
whole, weights = bones.whole, bones.weights
def shared(w):
    w = w.copy()
    for a, b in thorns.items(): w[:, sk.names.index(b)] += w[:, sk.names.index(a)]
    return weights(w[:, keep])
bones.whole = lambda w: whole(w[..., keep, :, :]); bones.weights = shared

he = g.Creature('BASILISK', bones, dict(head='Head')); he.skeleton(); body = he.body
def thin(*args):
    # the lids are only 2 mm thick, at 3 mm a fifth of the glow came through them. The rim doesn't sink with the rest when the eyes go dark, so it's never lit
    skin, lamp = he.whole, he.sheet == 3
    for side, x in (('L', -1), ('R', 1)):
        i = np.flatnonzero(lamp & (skin['pos'][:, 0] * x > 0)); look = -eyes.sink[f'Lamp_Eye_{side}']; rim = skin['nrm'][i] @ look < .2 * np.linalg.norm(look)
        skin['pos'][i] -= np.where(rim, 6, 1.8)[:, None] * skin['nrm'][i]
    body(*args)
he.body = thin
he.dress(do, Body={}, Head={}, Eye=dict(rough=.1, tint=(.4, .4, .4)), Lamp=dict(over='Eye', glow=2.1))

growl = lambda t: ('mouth:Dilophosaurus_Idle_Random_Peace', t); stone = lambda t: ('mouth:Amb_PS_Mineral_Rock_Debris_A', t); tail = lambda t: ('body:Red_Dragon_Foley_Tail_Swing', t); thud = lambda t: ('body:Movement_Bodyfall_Impact', t)
c = g.Clips(eyes.lit(np.load('game/anims.npz'), bones), {}); toes = lambda n: [bones.names.index(f'Toes_{s}{n}') for s in 'LR']      # eight feet, two pairs are enough to hear
# the game only has room for three of these. gnaw is last: it bites a wall that isn't there, but its id is out already
c.usual(['yawn', 'scratch', 'rear', 'gnaw'], dict(initiative='roar'), dict(
    Idle=[growl(3.)], Yawn=[('mouth:Dilophosaurus_State_Start', 1.1)], Scratch=[growl(.6)], Rear=[growl(1.2), ('Footstep_R', 3.32), ('Footstep_L', 3.46)], Gnaw=[stone(1.18), stone(1.66), stone(2.7), stone(4.4)], Ready=[('mouth:Dilophosaurus_Idle_Random_Combat', .3)],
    Walk=c.steps('walk', toes(3)), Run=c.steps('run', toes(3)), Initiative=[('mouth:Dilophosaurus_Skill_Shout', .9)], Die=[('Vocal_Death', .1), thud(2.4), thud(3.2), tail(3.8)]), feet=toes(1))
c.add('Lie_Down', 'bask', 0, 3., thud(2.)); c.add('Lying', c.still('bask', 3.)); c.add('Wake', 'wake'); c.add('Hiss', 'hiss', 0, None, ('mouth:Dilophosaurus_Idle_Random_Combat', .75))
c.blow('Bite', 'bite', .57, end=1.2); c.blow('Bite_Hold', 'bite_hold', .57, 1.55, 2.17, end=3.1, more=[('mouth:Dilophosaurus_Skill_Bite', .5), thud(1.55), thud(2.17)]); c.blow('Sweep', 'sweep', .9, more=[tail(.6)])
c.blow('Gaze', 'gaze', .9, start=.65, end=2.9, shout=0, more=[('Vocal_Shout', .6), ('mouth:CrSpell_Cast_StunningGaze', .75)]); c.blow('Gaze_Quick', 'gaze_quick', .5, start=.3, end=.95, shout=0, more=[('mouth:CrSpell_Cast_StunningGaze', .35)])
c.fill([('STAT_Sleep.*Start', 'Lie_Down'), ('STAT_Sleep.*Loop', 'Lying'), ('STAT_Sleep.*End', 'Wake'), ('^IDLE_Random_Combat_02', 'Hiss')], 'Bite')
for k in ('Scratch', 'Rear'): c.slots[k].append(c.slots['Yawn'].pop())      # fill() takes all three for the first one, the spectator calls them all 01
for k in ('Bite', 'Bite_Hold', 'Gaze', 'Gaze_Quick', 'Sweep'): he.spell(c, k)
he.moves(c.clips, c.slots)

he.being('low', 'monstrosity', 'Monstrosity', 5, dict(Target='Bite Gnaw Glance', Zone='Gaze', Shout='Sweep'), 'MONSTROSITY CANTSPEAK NO_POCKETS', 'Dilophosaurus', stroll=.326, run=1.429, radius=1.)
print(len(c.clips), 'moves'); he.save()
