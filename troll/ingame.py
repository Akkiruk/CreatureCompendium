# the troll in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
from types import SimpleNamespace
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd())
# skeleton.py reads the ogre's own file and that one stays on this PC, the other PC gets game/bones.npz
if os.path.exists('compare/van/ogre_moves.json'): import skeleton as sk; np.savez('game/bones.npz', names=sk.names, parents=sk.parents, rest=sk.rest)
else: sk = SimpleNamespace(**{k: v if k == 'rest' else v.tolist() for k, v in np.load('game/bones.npz').items()})
do = sys.argv[1:] or ['model', 'textures', 'moves']; ix = sk.names.index; feet = [ix(f'Toes_{s}') for s in 'LR']; BIG = 1.115       # same as in plan.py

# the ogre's bones are left-handed in the sculpt. Turned like this they come out as Larian has them
TURN = np.eye(4); TURN[:3, :3] = g.Bones.TO_SCULPT; right = lambda w: w @ np.where((np.linalg.det(w[..., :3, :3]) < 0)[..., None, None], TURN.T, np.eye(4))
rest = right(sk.rest); rest[ix('Dummy_OverheadFX'), :3, 3] = 0, 0, 2600 / BIG; rest = TURN.T @ rest @ TURN; rest[:, :3, 3] /= 1000
anims = {k: right(v) if k.endswith('_w') else v for k, v in np.load('game/anims.npz').items()}
ogre = SimpleNamespace(names=sk.names, parents=sk.parents, rest=rest, TO_SCULPT=g.Bones.TO_SCULPT, TALL=BIG)
eyes = g.Lamps(ogre, tall=BIG); del eyes.points['Lamp_Stump_R'], eyes.sink['Lamp_Stump_R']       # the wound is on the eyes' sheet too, but doesn't glow
bones = g.Hung(ogre, eyes.points); he = g.Creature('TROLL', bones, dict(head='Head_M')); he.skeleton()
skin = dict(np.load('game/mesh.npz')); skin['nrm'] = skin['shown']       # the normals it was baked with
# hair and fur can't get lighter than 27,000 triangles, with the usual sizes that leaves 4000 for his body 14 m away
he.mesh = lambda look, **k: g.Creature.mesh(he, look, skin, sizes=(56000, 42000), **k)
# the eyes barely glow by themselves, but their glow picture was released and its id has to stay
he.dress(do, Body={}, Head={}, Eye=dict(rough=.08, glow=.01), Hair=dict(cut=True), Lamp=dict(over='Eye', glow=.84))
# he swings and falls a good way out of the box he stands in, and what's outside of it can vanish at the edge of the screen
solid = [i for i, n in enumerate(sk.names) if not n.startswith('Dummy')]; far = np.concatenate([he.game(w[:, solid])[..., :3, 3].reshape(-1, 3) for k, w in anims.items() if k.endswith('_w')]); lo, hi = far.min(0) - .3, far.max(0) + .3
box = he.banks['VisualBank'][0].values; box |= {k: ' '.join(f'{x:.6g}' for x in v) for k, v in dict(BoundsMin=lo, BoundsMax=hi, Center=(lo + hi) / 2).items()}; box['Radius'] = f'{np.linalg.norm(hi - lo) / 2:.6g}'

snort = lambda t, k='RandomPeace': (f'mouth:FleshGolem_Voice_{k}', t); chew = lambda t: ('mouth:Ettercap_CUST_Eating_Chewing_Loop_01', t); claw = lambda t, side='right': (f'{side}:CrSpell_Cast_Claw', t); thud = lambda t: ('body:Movement_Bodyfall_Impact', t)
lit = {k[:-2]: [(-9, 99)] * 2 for k in anims if k.endswith('_t')} | dict(die=[(-9, 5.)] * 2, dead=[(99, 99)] * 2, rise=[(1.08, 99)] * 2)       # his eyes go out with the last breath
c = g.Clips(eyes.lit(anims, bones, lit), {}); stand, crouch = c.pose('idle'), c.pose('ready')
# the move called hide is him hiding something behind his back
c.usual(['scratch', 'nose', 'pick', 'sniff', 'stash'], dict(initiative='scream', stash='hide', hidden='ready', hide=c.ease(stand, crouch, .5), unhide=c.ease(crouch, stand, .5)), dict(
    Idle=[snort(2.2)], Scratch=[snort(.8), chew(3.5)], Nose=[snort(.4), ('mouth:FleshGolem_Voice_Antic', 1.45)], Pick=[('mouth:Ettercap_CUST_Eating_Claws', .7)], Sniff=[('mouth:SkeletalHound_Voice_Idle_Random_Sniffing', 1.4)], Stash=[snort(3.9)], Ready=[snort(.3, 'RandomCombat')],
    Initiative=[('Vocal_Initiative', .45)], Sneak=c.steps('sneak', feet), Die=[('Vocal_Death', .1), thud(2.3), thud(3.75), ('body:CrSpell_Impact_Slam', 3.75)]), feet=feet)
c.add('Lies', 'dead', 0, None, 'loop'); c.add('Rise', 'rise', 0, None, snort(1.1, 'Start'), ('Vocal_Shout', 3.45))        # down, not dead, the flesh knits itself together again
c.blow('Rend', 'rend', .37, .65, more=[claw(.3), claw(.58, 'left')]); c.blow('Bite', 'bite', .34, end=1.5, more=[chew(.63)]); c.blow('Slam', 'slam', .66, more=[('body:CrSpell_Impact_Slam', .66)])
c.blow('Eat', 'eat', 1.6, start=.5, end=4.6, shout=0, more=[chew(1.6), chew(4.15)])
c.fill(main='Rend')
for k in ('Rend', 'Bite'): he.spell(c, k, True)
he.spell(c, 'Slam'); he.spell(c, 'Eat')
he.pose(c, 'Lies', 'Rise'); he.moves(c.clips, c.slots, he.follow('Dummy_MouthFX'))

# .7 is what Larian's ogre has
he.being('giant', 'giant', 'Giant', 6, dict(Target='Rend Bite Eat', Zone='Slam'), 'GIANT TROLL MONSTER', 'FleshGolem', stroll=1.12, run=4.2, radius=.7, height=2.5, statuses=['COMPENDIUM_TROLL_REGROWING', 'COMPENDIUM_TROLL_NOT_DEAD'])
print(len(c.clips), 'moves'); he.save()
