# the troglodyte in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
from types import SimpleNamespace
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
do = sys.argv[1:] or ['model', 'textures', 'moves']
joints = np.load('game/bones.npz'); names, parents = joints['names'].tolist(), joints['parents'].tolist(); rest = np.tile(np.eye(4), (len(names), 1, 1)); rest[:, :3, 3] = joints['spots']; at = lambda n: tuple(joints['spots'][names.index(n)])
eyes = g.Lamps(SimpleNamespace(names=names, parents=parents, REST=rest))

# his own Dummy_Root is the first bone, Bones brings one too
mouth = tuple((np.array(at('LipLow1_R')) + at('LipLow1_L')) / 2)
bones = g.Bones(names[1:], [p - 1 for p in parents[1:]], rest[1:], 1700, dict(**eyes.points, Dummy_BodyFX=('Spine1_M', at('Spine1_M')), Dummy_ChestFX=('Chest_M', at('Chest_M')), Dummy_StatusFX=('Spine2_M', at('Spine2_M')), Dummy_MouthFX=('Jaw_M', mouth), Dummy_CastFX=('Jaw_M', mouth), Dummy_HeadFX=('Head_M', at('Head_M')),
    Dummy_R_HandFX=('Wrist_R', at('Dummy_R_Hand')), Dummy_L_HandFX=('Wrist_L', at('Dummy_L_Hand'))))
whole, weights = bones.whole, bones.weights; bones.whole = lambda w: whole(w[..., 1:, :, :]); bones.weights = lambda w: weights(w[:, 1:])
he = g.Creature('TROGLODYTE', bones, dict(head='Head_M')); he.skeleton()
# the glow is a layer of its own so it can go out. The eye under it keeps a trace, the id of its glow picture is out already
he.dress(do, Body={}, Head={}, Eye=dict(glow=.01), Lamp=dict(over='Eye', glow=1.4))

moves = np.load('game/moves.npz')       # anims.npz is only the old standing loop
lit = {k[:-2]: [(-9, 99)] * 2 for k in moves if k.endswith('_t')} | dict(die=[(-9, 4.6)] * 2, dead=[(99, 99)] * 2)
moves = eyes.lit(moves, bones, lit)
# the tail, a jump and the claws reach far out of the box he stands in, and what's outside of it can vanish at the edge of the screen
far = np.concatenate([he.game(w[:, bones.first:])[..., :3, 3].reshape(-1, 3) for k, w in moves.items() if k.endswith('_w') and k != 'hang_w']); lo, hi = far.min(0) - .3, far.max(0) + .3
box = he.banks['VisualBank'][0].values; box |= {k: ' '.join(f'{x:.6g}' for x in v) for k, v in dict(BoundsMin=lo, BoundsMax=hi, Center=(lo + hi) / 2).items()}; box['Radius'] = f'{np.linalg.norm(hi - lo) / 2:.6g}'

mutter = lambda t, n=1: (f'mouth:Meazel_Idle_Random_Peace_0{n}', t); claw = lambda t, side='right': (f'{side}:CrSpell_Cast_ClawTiny', t); sniff = lambda t: ('mouth:SkeletalHound_Voice_Idle_Random_Sniffing', t); chew = lambda t: ('mouth:Ettercap_CUST_Eating_Chewing_Loop_01', t); thud = lambda t: ('body:Movement_Bodyfall_Impact', t)
c = g.Clips(moves, {}); feet = [bones.names.index(f'Toes_{s}') for s in 'LR']
# only three of these ever play. He has nothing to tear or eat in the game, so scratch and eat aren't among them, but their ids are out
c.usual(['lick', 'sniff', 'pushups', 'cower', 'scratch', 'eat'], dict(hide=c.cut('hide', 0, 1.5), hidden=c.still('hide', 1.5), unhide=c.cut('hide', 2.7), initiative='brave'), dict(      # hide has all three in one
    Idle=[mutter(1.5)], Lick=[mutter(3.2, 2)], Sniff=[sniff(.9)], Pushups=[mutter(.3, 3)], Cower=[mutter(.4, 3)], Scratch=[mutter(.8, 2)], Eat=[chew(.8)], Ready=[('mouth:Meazel_Idle_Random_Combat_01', .2)],
    Initiative=[('Vocal_Initiative', .85)], Sneak=c.steps('sneak', feet), Wake=[mutter(1.7, 2)], Die=[('Vocal_Death', .1), thud(1.5), thud(3.45)]), feet=feet)
# cut on whole pictures, or one goes missing in the middle of a swing
c.blow('Frenzy', 'frenzy', .33, .53, .9, start=.2, more=[claw(.3), claw(.5, 'left')]); c.blow('Bite', 'gulp', .98, start=.8333, end=1.6, more=[claw(.38), chew(1.45)])
c.blow('Tail', 'tail', .63, start=.4667, end=.9333, more=[('body:CrSpell_Cast_StoneThrow_Whoosh', .5)]); c.blow('Pounce', 'pounce', .7, start=.3, more=[claw(.46)])
c.blow('Stench', 'stench', .7, start=.5, end=1.6, shout=0, more=[('body:CrSpell_Cast_SporeCloud', .55)]); c.blow('Call', 'call', .5, start=.3, end=1.4, shout=0, more=[('Vocal_Shout', .36), ('mouth:Meazel_Shout', 1.05)])
c.fill([(f'Skill_Dash.*{k}', f'Pounce{n}') for k, n in (('Antic', '_Antic'), ('Attack', ''), ('Recover', '_Recover'))], main='Tail')       # the tail is for whoever walks away from him
for k in ('Sniff', 'Pushups'): c.slots[k].append(c.slots['Lick'].pop())      # fill() takes all three for the first one
for k, near in (('Frenzy', True), ('Bite', True), ('Stench', False), ('Call', False)): he.spell(c, k, near)
he.moves(c.clips, c.slots)

he.being('small', 'humanoid', 'Humanoid', 4, dict(Target='Frenzy Bite', Shout='Stench Call'), 'HUMANOID MONSTER', 'Meazel', stroll=.98, run=4.6, radius=.5, height=1.41)
print(len(c.clips), 'moves,', len(bones.names), 'bones'); he.save()
