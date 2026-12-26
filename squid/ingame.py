# the vampire squid in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
# two bodies on the same bones: the one that lives, and the one that dried out on the beach
import sys, os, json, numpy as np
sys.path.insert(0, '../compendium/kit/engine')
import gamefiles as g
do = sys.argv[1:] or ['model', 'textures', 'moves']; rig, m, dead = np.load('game/rig.npz'), np.load('game/mesh.npz'), np.load('game/pose_dead.npz'); names = [str(n) for n in rig['names']]
at = lambda n: tuple(rig['frames'][names.index(n), :3, 3]); moves = {}
for k, w in np.load('game/anims.npz').items():
    if w.ndim == 4: moves[k + '_w'] = w.astype(float) @ rig['frames']; moves[k + '_t'] = np.arange(len(w)) / 30
def bones(high): return g.Bones(names, [int(p) for p in rig['parents']], rig['frames'], high, dict(Dummy_BodyFX=('Mantle2_M', at('Mantle2_M')), Dummy_ChestFX=('Mantle2_M', at('Mantle2_M')), Dummy_StatusFX=('Head_M', at('Head_M')), Dummy_MouthFX=('BeakLow_M', at('BeakLow_M')),
    Dummy_CastFX=('Head_M', at('Head_M')), Dummy_HeadFX=('Head_M', at('Head_M')), Dummy_R_HandFX=('Arm1_R_08', at('Arm1_R_08')), Dummy_L_HandFX=('Arm1_L_08', at('Arm1_L_08'))))
weights = np.zeros((len(m['pos']), len(names))); np.add.at(weights, (np.arange(len(weights))[:, None], rig['joints']), rig['weights'])
like = g.E.fromstring(json.load(open(g.LARIAN + '/characters.json', encoding='utf8'))['ee43537f-450b-4fed-a2f9-7f8a402a4c64'][2])      # Larian's own, which never got a body worth showing
family = dict(parent='102d6489-a684-4921-9d0b-10298495fc2c', race='Monstrosity', CanClimbLadders=False, tags=['f6fd70e6-73d3-4a12-a77e-f24f30b3b424', '90101158-141e-4896-8e60-f8db03f6dde3', '693d950b-2617-43ac-8e3c-2ff5fda7f956'])

def beached():
    """flat on the sand and it only ever lies there"""
    b = bones(700); it = g.Creature('DEADSQUID', b, dict(head='Head_M')); it.skeleton(); F = m['tri']; pos = dead['rest']
    # its points moved when the webbing collapsed, so the light needs new directions: from the way it lies, turned back
    mix = np.einsum('ij,ijkl->ikl', rig['weights'], dead['move'][rig['joints']])[:, :3]; lies = np.einsum('ikl,il->ik', mix, np.c_[pos, np.ones(len(pos))]); n = np.zeros_like(lies); face = np.cross(lies[F[:, 1]] - lies[F[:, 0]], lies[F[:, 2]] - lies[F[:, 0]])
    for i in range(3): np.add.at(n, F[:, i], face)
    n = np.linalg.solve(mix[:, :, :3], n[..., None])[..., 0]; it.mesh({0: ('Skin', it.skin('Skin', 'dead', fresh='textures' in do))}, dict(m, pos=pos, nrm=g.unit(n), weights=weights)); c = g.Clips(moves, {}, b.whole)
    c.add('Dead', 'dead', 0, None, 'loop'); c.add('Cut', 'harvest', 0, None, ('body:MudGolem_Foley_General_Medium', .2), ('body:MudGolem_Foley_General_Long', 1.)); c.fill([('^REAC', 'Cut'), ('', 'Dead')]); it.moves(c.clips, c.slots)
    print('dead', it.template('Compendium_Squid_Beached', like, look=it.character(), stats='Compendium_Squid_Beached', title='beached', level=4, height=.7, radius=.8, archetype='base', loot=['Compendium_Squid_Beached'], **family)); it.save()

b = bones(2100); he = g.Creature('SQUID', b, dict(head='Head_M')); he.skeleton(); he.mesh({0: ('Skin', he.skin('Skin', 'live', fresh='textures' in do))}, dict(m, weights=weights))
splash = lambda t, k='Medium': (f'body:MudGolem_Foley_General_{k}', t); arm = lambda t, side='right': (f'{side}:Dark_Vine_Tentacle_Foley_Attack', t); c = g.Clips(moves, {}, b.whole)
c.usual(['look', 'stretch'], dict(walk='swim', run='flee'), dict(Idle=[splash(.5, 'Long'), splash(3.4)], Look=[splash(.8), splash(3.)], Stretch=[splash(.2, 'Long'), splash(2.5)], Ready=[splash(.3)], Walk=[splash(.1, 'Long'), splash(2.5)], Run=[splash(.05, 'Short'), splash(.8, 'Short')], Dodge=[('Vocal_Dodge', .02), splash(.1)],
    Hit=[('Vocal_Pain', .03)], Hit_Back=[('Vocal_Pain', .03)], Hide=[arm(.2), arm(.5, 'left')], Unhide=[arm(.1), splash(.5)], Spawn=[splash(.1, 'Long'), ('Vocal_Initiative', 1.4)], Initiative=[('Vocal_Initiative', .1)], Die=[('Vocal_Death', .05), ('body:CrSpell_Impact_Tentacle', 2.4)]))
c.attack('Grab', 'grab', .6, 1.6, ('Vocal_Attack', .35), arm(.62), arm(.74, 'left'), ('React', .9), ('Cast', .98), ('mouth:CrSpell_Impact_Bite', 1.18)); c.attack('Glow', 'glow', 1.2, 2., splash(.1), ('Vocal_Shout', 1.1), ('React', 1.25), ('Cast', 1.4))
c.attack('Fold', 'hide', .3, 1.45, ('Vocal_Shout', .1), arm(.2), arm(.5, 'left'), ('Cast', 1.3))
c.fill(main='Grab'); he.spell(c, 'Grab'); he.spell(c, 'Glow'); he.spell(c, 'Fold'); he.pose(c, 'Hidden', 'Unhide'); he.moves(c.clips, c.slots)
print('spawn', he.template('Compendium_Squid', like, look=he.character(), stats='Compendium_Squid', title='squid', level=10, stroll=1.1, run=4., height=2.1, radius=.8, archetype='compendium_squid', loot=['Compendium_Squid'], spells=['Target_Compendium_Squid_Grab', 'Shout_Compendium_Squid_Glow', 'Shout_Compendium_Squid_InsideOut', 'Projectile_Jump_Spectator'], **family,
    voice={k: f'ElementalWater_Voice_{v}' for k, v in dict(Attack='Attack', Pain='Pain', Death='Death', Dodge='Dodge', Initiative='Initiative', Shout='Utility_Shout', Spawn='Utility_Spawn', Victory='Victory').items()}))
print(len(c.clips), 'moves'); beached(); he.save()
