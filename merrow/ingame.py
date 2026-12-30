# the merrow in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
from types import SimpleNamespace
from scipy.spatial.transform import Rotation as R
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk; sk.load()
do = sys.argv[1:] or ['model', 'textures', 'moves']; ix = sk.names.index; REST = sk.rests(); at = lambda n: tuple(REST[ix(n), :3, 3]); SPEAR = 'hold', 'spear_ready', 'spear_stab', 'harpoon'

# the game wants a shaft along -Z of the hand point and the fingers along -X, ours is turned another way
GAME = g.Bones.TO_SCULPT.T; hands = [ix(f'Dummy_{s}_Hand') for s in 'RL']; chest = ix('Chest_M')
def gripped(w): w = w.copy(); w[..., hands, :3, :3] = w[..., hands, :3, :3] @ np.diag([-1., 1, 1]) @ GAME; return w
# where the spear hangs on his back, left of the sail with the claw down: middle of the shaft from his chest, then sideways, forward and round itself in degrees
spot = np.array([-278., -417, -180]); side, lean, roll = np.radians([-16.2, 46.7, 2.8])
shaft = np.array([np.sin(side), np.sin(lean) * np.cos(side), np.cos(lean) * np.cos(side)]); flat = np.array([0, -1., 0]); flat -= shaft * (flat @ shaft); flat = R.from_rotvec(shaft * roll).apply(flat / np.linalg.norm(flat))
back = np.eye(4); back[:3, :3] = np.stack([np.cross(shaft, flat), flat, shaft], 1); stowed = back.copy(); back[:3, 3] = spot; stowed[:3, 3] = spot + shaft * 551       # its fist end is 55 cm from there
back[:3, :3] = back[:3, :3] @ GAME; stowed[:3, :3] = stowed[:3, :3] @ GAME
def his(w): return np.concatenate([w[..., 1:, :, :], np.repeat(w[..., [chest], :, :] @ back, 2, -3)], -3)       # Bones makes a root of its own

him = SimpleNamespace(names=[*sk.names[1:], 'Dummy_Sheath_Upper_L', 'Dummy_Sheath_Upper_R'], parents=[p - 1 for p in sk.parents[1:]] + [chest - 1] * 2, REST=his(gripped(REST)))
eyes = g.Lamps(SimpleNamespace(names=sk.names, parents=sk.parents, REST=REST))
bones = g.Bones.of(him, 2900, dict(**eyes.points, Dummy_BodyFX=('Spine2_M', at('Spine2_M')), Dummy_ChestFX=('Chest_M', at('Chest_M')), Dummy_StatusFX=('Chest_M', at('Chest_M')), Dummy_HeadFX=('Head_M', at('Head_M')), Dummy_MouthFX=('Jaw_M', at('LipLow_M')),
    Dummy_CastFX=('Wrist_R', at('Dummy_R_Hand')), Dummy_R_HandFX=('Wrist_R', at('Dummy_R_Hand')), Dummy_L_HandFX=('Wrist_L', at('Dummy_L_Hand'))))       # the rope starts at his hand
he = g.Creature('MERROW', bones, dict(head='Head_M')); he.skeleton()
skin = dict(np.load('game/mesh.npz')); skin['weights'] = np.pad(skin['weights'][:, 1:], ((0, 0), (0, 2)))
# fins can't get much lighter, with the usual sizes his body had 10,000 triangles left 14 m away
he.mesh = lambda look, **k: g.Creature.mesh(he, look, skin, sizes=(48000, 30000), **k)
he.dress(do, Body={}, Head={}, Eye=dict(rough=.9, tint=(.4, .4, .4), glow=.01), Fins=dict(cut=True, files='thin'), Lamp=dict(over='Eye', glow=1.54))       # the .01 only keeps an id that's out already

moves = np.load('game/anims.npz'); anims = {}
for k in [k[:-2] for k in moves if k.endswith('_t')]:
    t, w = moves[k + '_t'], gripped(moves[k + '_w'])
    if k not in SPEAR: w[:, hands[0]] = w[:, chest] @ stowed       # his hands are open in all the others, so the spear stays on his back
    if k == 'harpoon': w[t > .74, hands[0], 2, 3] -= 5000; w[-3:, hands[0]] = w[-3:, chest] @ stowed       # it's stuck in somebody until he has hauled them in
    anims |= {k + '_t': t, k + '_w': his(w)}
# the fins and the tail go a long way out of the box he was sculpted in, and what's outside of it can vanish at the edge of the screen.
# not in arrive, his tail is still 8 m under the floor there
far = np.concatenate([he.game(w[:, :-2])[..., :3, 3].reshape(-1, 3) for k, w in anims.items() if k.endswith('_w') and k not in ('harpoon_w', 'arrive_w')]); lo, hi = far.min(0) - .3, far.max(0) + .3
box = he.banks['VisualBank'][0].values; box |= {k: ' '.join(f'{x:.6g}' for x in v) for k, v in dict(BoundsMin=lo, BoundsMax=hi, Center=(lo + hi) / 2).items()}; box['Radius'] = f'{np.linalg.norm(hi - lo) / 2:.6g}'
lit = {k[:-2]: [(-9, 99)] * 2 for k in anims if k.endswith('_t')} | dict(die=[(-9, 7.)] * 2, dead=[(99, 99)] * 2, sleep=[(-9, 2.9)] * 2, asleep=[(99, 99)] * 2, wake=[(.4, 99)] * 2)

gurgle = lambda t, k='Peace': (f'mouth:Sahuagin_Voice_Idle_Random_{k}', t); drag = lambda t: ('body:Bulette_LOCO_Movement_Slow', t); wet = lambda t: ('body:ElementalWater_Foley_Dodge', t); smack = lambda t, side='right': (f'{side}:CrSpell_Impact_Claw', t)
c = g.Clips(eyes.lit(anims, bones, lit), {})
# three of these get played. count and guard are about a pile of things the game doesn't have, but their ids are out already
c.usual(['itch', 'gulp', 'dry', 'count', 'guard'], dict(initiative='roar'), dict(
    Idle=[gurgle(2.)], Count=[('right:Item_Objects_Coins_Pickup_Normal', 1.5), gurgle(3.6)], Itch=[gurgle(.8)], Gulp=[wet(1.3), gurgle(1.9)], Guard=[drag(.5), gurgle(1.4)], Dry=[gurgle(1.95), gurgle(2.35)], Ready=[gurgle(.4, 'Combat')], Walk=[drag(.2)], Run=[drag(.05)], Sneak=[drag(.3)], Dodge=[('Vocal_Dodge', .05), drag(.1)],
    Spawn=[('body:ElementalWater_Foley_Spawn', 2.2), ('Vocal_Shout', 5.4)], Initiative=[('Vocal_Initiative', .5)], Die=[('Vocal_Death', .1), ('body:Movement_Bodyfall_Impact', 2.8), drag(4.6)]))
c.add('Swim', 'swim', 0, None, 'loop'); c.add('Hold', 'hold', 0, None, 'loop'); c.add('Spear_Ready', 'spear_ready', 0, None, 'loop'); c.add('Spear_Growl', 'spear_ready', 0, None, gurgle(.4, 'Combat'))
c.blow('Rend', 'rend', .54, .96, end=1.7, more=[('right:CrSpell_Cast_Claw', .44), ('left:CrSpell_Cast_Claw', .88), smack(1.42)]); c.blow('Bite', 'bite', .33, end=1.); c.blow('Pound', 'pound', .62, .95, 1.28, end=2.4, more=[smack(.64), smack(1.3), smack(2.1)])
c.blow('Sweep', 'sweep', .76, more=[drag(.4), ('body:Whoosh_Combat', .66)]); c.blow('Harpoon', 'harpoon', .73, end=2.6, more=[('right:Whoosh_Throw', .68), ('right:CrSpell_Cast_RetrievingShot', 1.2)]); c.blow('Stab', 'spear_stab', .46, more=[('right:Whoosh_Combat', .38)])
c.fill([('LOCO_Swim', 'Swim')], 'Rend')
for k in ('Gulp', 'Dry'): c.slots[k].append(c.slots['Itch'].pop())       # fill() takes all three for the first one

# with the spear in his hand he stands and stabs with it
swap = dict(Idle='Hold', Itch='Hold', Gulp='Hold', Dry='Hold', Ready='Spear_Ready', Growl='Spear_Growl', Rend='Stab', Rend_Antic='Stab_Antic', Rend_Recover='Stab_Recover'); armed = {key: swap[k] for k in swap for key in c.slots[k]}
for k in ('Rend', 'Bite', 'Pound'): he.spell(c, k, True)
he.spell(c, 'Sweep'); he.spell(c, 'Harpoon'); he.moves(c.clips, c.slots)
play = {key: k for k, keys in c.slots.items() for key in keys} | armed; sets = he.banks['AnimationSetBank'][0].kids[0].kids[0].kids[0]
for kind in ('trident', 'spear', 'dagger'): sets.kids += (g.Node('Object', g.Node('Animation', *(g.Node('Object', ID=he.id('move', k), MapKey=key) for key, k in play.items())), FallBackSubSet='', MapKey=g.ARMED[kind]),)

he.being('big', 'monstrosity', 'Monstrosity', 10, dict(Target='Rend Bite Harpoon Pound', Zone='Sweep'), 'MONSTROSITY', 'Sahuagin', stroll=1.022, run=2.772, radius=.8, height=2.6, Equipment='EQP_Compendium_Merrow')
print(len(bones.names), 'bones,', len(c.clips), 'moves'); he.save()
