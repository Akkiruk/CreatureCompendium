# the nothic in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
# larian/ comes from kit/vanilla.py banks Ghoul
import sys, os, json, numpy as np
sys.path.insert(0, '../compendium/kit/engine')
import gamefiles as g, skeleton as sk
RES = '../compendium/kit/larian/'; do = sys.argv[1:] or ['model', 'textures', 'moves']; ix = sk.names.index
ghoul = next(n for n in g.entries(RES + 'Ghoul/SharedDev_Ghoul_Body.lsx', 'SkeletonBank') if g.value(n, 'Name') == 'GHOUL_Base')
he = g.Creature('NOTHIC', sk, dict(skeleton=ghoul, size=1.175, blueprint='e967203a-d30a-6aa8-9dfb-0315b0698e03', sets=['ef396c9a-6e80-e0b9-393c-ad3b6d0122a4', 'ea50c438-e9a8-f037-274f-5fb841d118ca'])); he.skeleton()

look = {i: (n, he.skin(n, fresh='textures' in do, **more)) for i, (n, more) in enumerate((('Body', {}), ('Head', {}), ('Eye', dict(base='CHAR_BASE_GM', glow=1.5))))}; he.mesh(look, again='model' in do)

# ours are whole, the game wants wind-up, strike and recovery apart, and plays "ready" while you pick a target
c = g.Clips(np.load('game/anims.npz'), json.load(open(RES + 'Ghoul/slots.json'))['GHOUL_Base']); clip = c.add; feet = ix('Toes_L'), ix('Toes_R')
STAND, READY, SWAY = map(c.pose, ('idle', 'ready', 'dazed'))
clip('Idle', 'idle', 0, None, 'loop', keys=['IDLE_Still_Peace_01'])
clip('Look', 'look', 0, None, ('mouth:Ghoul_Idle_Random_Peace_01', .3), keys=['IDLE_Random_Peace_01']); clip('Scratch', 'scratch', 0, None, ('mouth:Ghoul_Idle_Random_Peace_02', .3), keys=['IDLE_Random_Peace_02']); clip('Count', 'count', 0, None, ('mouth:Ghoul_Idle_Random_Peace_03', .3), keys=['IDLE_Random_Peace_03'])
clip('Ready', 'ready', 0, None, 'loop', keys=['IDLE_Still_Combat_01', 'IDLE_Still_Combat_02', 'CMBT_Melee_RHand_01_Loop', 'CMBT_Skill_Shout_01_Loop'])
for i in (1, 2, 3): clip(f'Growl_{i}', 'ready', 0, None, (f'mouth:Ghoul_Idle_Random_Combat_0{i}', .3), keys=[f'IDLE_Random_Combat_0{i}'])
clip('Walk', 'walk', 0, None, 'loop', *c.steps('walk', feet), keys=['LOCO_Stroll_F_Peace_01', 'LOCO_Walk_F_Peace_01'])
clip('Run', 'run', 0, None, 'loop', *c.steps('run', feet), keys=['LOCO_Run_F_Peace_01', 'LOCO_Run_F_Peace_01_Passive', 'LOCO_Sprint_F_Combat_01', 'LOCO_Sprint_F_Combat_01_Passive'])
clip('Prepare', c.ease(STAND, READY, .4), keys=['CMBT_Melee_RHand_01_Prepare', 'CMBT_Skill_Shout_01_Prepare']); clip('Cancel', c.ease(READY, STAND, .4), keys=['CMBT_Melee_RHand_01_Cancel', '5fdb66be-7506-411a-a7ea-c4783288aac8'])
clip('Lunge', 'run', 0, .33, keys=['CMBT_Melee_RHand_01_Dash'])
clip('Claw_Antic', 'claw', 0, .2, ('Vocal_Attack', .02), keys=['CMBT_Melee_RHand_01_Antic']); clip('Claw_Recover', 'claw', .67, None, keys=['CMBT_Melee_RHand_01_Recover'])
clip('Claw', 'claw', .2, .67, ('React', .25), ('CastSlash', .28), ('VFX_Slash_Cast_01', .28), ('Cast', .32), ('VFX_Slash_Hit_01', .32), ('VFX_Slash_Cast_02', .5), ('Cast2', .55), ('VFX_Slash_Hit_02', .55), keys=['CMBT_Melee_RHand_01_Attack', 'CMBT_Melee_RHand_01_Attack_HIGH', 'CMBT_Melee_RHand_01_Attack_LOW'])
clip('Bite_Antic', 'bite', 0, .33, ('Vocal_Attack', .2)); clip('Bite', 'bite', .33, .8, ('React', .36), ('Cast', .47)); clip('Bite_Recover', 'bite', .8)
clip('Scream_Antic', 'scream', 0, .33, ('Vocal_Shout', .25), keys=['CMBT_Skill_Shout_01_Antic']); clip('Scream', 'scream', .33, 1.5, ('React', .35), ('Cast', .43), keys=['CMBT_Skill_Shout_01_Attack']); clip('Scream_Recover', 'scream', 1.5, None, keys=['CMBT_Skill_Shout_01_Recover'])
clip('Gaze_Antic', 'gaze', 0, .37); clip('Gaze', 'gaze', .37, 1.4, ('React', .4), ('Cast', .57)); clip('Gaze_Recover', 'gaze', 1.4)
clip('Insight_Antic', 'insight', 0, .5, ('mouth:Ghoul_State_Start', .1)); clip('Insight', 'insight', .5, 1.87, ('Cast', .67)); clip('Insight_Recover', 'insight', 1.87)
clip('Drink_Antic', 'drink', 0, 1.27, ('VFX_Bottle', .28), ('mouth:HUM_F_Rig_DFLT_UTIL_Use_Drink_01', .9)); clip('Drink', 'drink', 1.27, 2.13, ('Cast', 1.9)); clip('Drink_Recover', 'drink', 2.13, None, ('VFX_BottleGone', 2.7))
clip('Initiative', 'scream', 0, None, ('Vocal_Initiative', .3), keys=['CMBT_Initiative_01']); clip('Dodge', 'dodge', 0, None, ('Vocal_Dodge', .05), keys=['REAC_Dodge_F_01', 'REAC_Dodge_B_01'])
clip('Hit', 'hit', 0, None, ('Vocal_Pain', .03), keys=['REAC_Hit_F_01']); clip('Hit_Back', 'hit_back', 0, None, ('Vocal_Pain', .03), keys=['REAC_Hit_B_01'])
clip('Dazed_Start', c.ease(STAND, SWAY, .5), keys=['STAT_Weakened_01_Start']); clip('Dazed', 'dazed', 0, None, 'loop', keys=['STAT_Weakened_01_Loop']); clip('Dazed_End', c.ease(SWAY, STAND, .5), keys=['STAT_Weakened_Combat_01_End', 'STAT_Weakened_Peace_01_End'])
clip('Hide', 'hide', keys=['STAT_Sneak_Combat_01_Start']); clip('Hidden', 'hidden', 0, None, 'loop', keys=['STAT_Sneak_Combat_01_Loop']); clip('Unhide', 'unhide', keys=['STAT_Sneak_Combat_01_End', 'STAT_Sneak_Peace_01_End'])
clip('Spawn', 'spawn', 0, None, ('Vocal_Initiative', 1.6), keys=['UTIL_Spawn_01', 'UTIL_Spawn_02'])
clip('Die', 'die', 0, None, ('Vocal_Death', .05), ('body:CrSpell_Impact_Slam', 2.15), keys=['DIE_Generic_KO_01', 'DIE_Magical_External_01', 'DIE_Physical_Stationary_Back_01', 'DIE_Physical_Stationary_Front_01']); clip('Dead', 'dead', keys=['DIE_DeathPoses_01'])
for k in ('Claw', 'Bite', 'Gaze', 'Insight', 'Drink'): he.spell(c, k, k in ('Claw', 'Bite'))

there = sk.posed('ghoul_CMBT_Melee_RHand_01_Attack', 0); held = {f'Dummy_{s}_{k}_IK': (ix(f'{b}_{s}'), np.linalg.inv(there[ix(f'{b}_{s}')]) @ there[ix(f'Dummy_{s}_{k}_IK')]) for k, b in (('Foot', 'Ankle'), ('Hand', 'Wrist')) for s in 'LR'}
# these run on the moves once they're in the game's own space, metres and facing -z
rest = he.rest.copy()
for n in ('Dummy_OverheadFX', 'Dummy_Playerlight'): rest[ix(n), :3, 3] = 0, 1.85, -.25       # he's bent over, his name and health bar go above the hump
eye = rest[ix('Eye_M')]; whole = he.whole; front = (whole['pos'][he.sheet == 2] / 1000 @ he.turn[:3, :3])[:, 2].min(); pupil = np.linalg.inv(eye) @ np.append(eye[:2, 3], (front, 1))
# a bottle stands on the hand point with its neck up: in his curled fingers, aimed at the mouth when he drinks
sip = he.game(c.clips['Drink'][1])[19]; chin = whole['weights'][:, ix('Jaw_M')] > .9; at = lambda n: sip[ix(n), :3, 3]
mouth = sip[ix('Jaw_M')] @ np.linalg.inv(rest[ix('Jaw_M')]) @ np.append((whole['pos'][chin] / 1000 @ he.turn[:3, :3]).mean(0), 1)
palm = np.mean([at(f'{n}_R') for n in ('IndexFinger3', 'MiddleFinger3', 'RingFinger3', 'ThumbFinger3', 'MiddleFinger1', 'IndexFinger1')], 0); up = mouth[:3] - palm; up /= np.linalg.norm(up)
side = np.cross(up, at('MiddleFinger1_R') - at('Wrist_R')); side /= np.linalg.norm(side); grip = np.eye(4); grip[:3, :3] = np.stack([side, up, np.cross(side, up)], 1); grip[:3, 3] = palm - up * .11; grip = np.linalg.inv(sip[ix('Wrist_R')]) @ grip
def helpers(w):
    """the game finds hands and feet by these, and wants the root bone to stay put"""
    w = w.copy()
    for i, n in enumerate(sk.names):
        if sk.parents[i] == 0 and n != 'Root_M': w[:, i] = rest[i]
    for n, (b, rel) in held.items(): r = rel.copy(); r[:3, 3] = 0; w[:, ix(n)] = w[:, b] @ r
    w[:, ix('Dummy_CastFX')] = w[:, ix('Eye_M')]; w[:, ix('Dummy_CastFX'), :3, 3] = (w[:, ix('Eye_M')] @ pupil)[:, :3]        # rays start there
    w[:, ix('Dummy_R_HandFX')] = w[:, ix('Wrist_R')] @ grip
    w[:, 0] = np.eye(4); return w
he.moves(c.clips, c.slots, helpers)
body = he.character(); like = g.E.fromstring(json.load(open(RES + 'characters.json', encoding='utf8'))['62dea8a9-f623-4ca8-867a-cefe27f741ac'][2])
for name, level in (('Compendium_Nothic', 4), ('Compendium_Nothic_Old', 10)):      # the old ones are for act 3
    print('spawn', name, he.template(name, like, parent='295fdec1-7c6c-4323-bac2-76026ef95710', look=body, stats=name, race='4bd6dcba-b21c-4d83-90fe-21bf84ecd50b', title='nothic', level=level, stroll=.75, run=4.3, height=1.9, radius=.45, archetype='compendium_nothic', loot=['Compendium_Nothic'],
        spells=['Target_Compendium_Nothic_Claws', 'Target_Compendium_Nothic_Gaze', 'Target_Compendium_Nothic_Insight', 'Shout_Compendium_Nothic_Drink'], statuses=['COMPENDIUM_NOTHIC_SIGHT'], tags=['eae44d86-3321-4a0a-811d-4fd8e48b5723', 'f6fd70e6-73d3-4a12-a77e-f24f30b3b424']))
print('drink effect', g.effect('Nothic_Drink', ('19a1dd88-e4c2-f2bb-883b-ec7fa8d915f4', 'Dummy_R_HandFX', 'VFX_Bottle', 'VFX_BottleGone'), ('12f0ee37-b854-b4ea-d463-acba2e9b4b46', 'Dummy_Root', 'Cast'), ('563dd2bc-d6fe-f51b-18e6-56dcf8c56ec9', 'Dummy_BodyFX', 'Cast')))
g.barks('Nothic', [line.split(' = ')[0] for line in open('src/text.txt', encoding='utf-8') if line.startswith('secret_')], [he.id('template', n) for n in ('Compendium_Nothic', 'Compendium_Nothic_Old')])
print(len(c.clips), 'moves'); he.save()
