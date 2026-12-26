# the monodrone in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
# larian/ comes from kit/vanilla.py banks Imp
import sys, os, json, numpy as np
sys.path.insert(0, '../compendium/kit/engine')
import gamefiles as g, skeleton as sk
RES = '../compendium/kit/larian/'; do = sys.argv[1:] or ['model', 'textures', 'moves']; ix = sk.names.index
imp = next(n for n in g.entries(RES + 'Imp/Shared_Imp_Body.lsx', 'SkeletonBank') if g.value(n, 'Name') == 'IMP_Base')
he = g.Creature('MONODRONE', sk, dict(skeleton=imp, size=1, blueprint='3c42ecdf-5909-3ffe-5d66-4634966155bb', sets=['64b654ce-55ae-a1ac-92ad-a3c4c6afd9b7', 'd66b7586-335f-b957-77de-162f42499ea8'])); he.skeleton()
brass = dict(base='CHAR_BASE', metal=True); look = {i: (n, he.skin(n, fresh='textures' in do, **more)) for i, (n, more) in enumerate((('Body', brass), ('Head', brass), ('Eye', dict(base='CHAR_BASE_GM', glow=2.))))}; he.mesh(look, again='model' in do)

c = g.Clips(np.load('game/anims.npz'), {}); feet = ix('Toes_L'), ix('Toes_R')
move = lambda t: ('body:Automaton_Foley_Move', t); tick = lambda t: ('body:Automaton_Antic', t); swish = lambda t: ('right:Automaton_Attack', t); wings = lambda t=0.: ('body:Automaton_Foley_Hover', t)
c.usual(['salute', 'polish', 'jam'], {}, dict(
    Idle=[tick(2.1), tick(5.9)], Ready=[tick(.4)], Salute=[move(.15), move(1.6)], Polish=[move(.2), ('left:Automaton_Foley_Move', .8)], Jam=[('body:Automaton_State_Dazed_Start', .5), ('left:CrSpell_Impact_Slam', 2.1), ('body:Automaton_Recover', 2.2)],
    Walk=c.steps('walk', feet) + [move(0)], Run=c.steps('run', feet), Dodge=[('Vocal_Dodge', .05)], Hit=[('Vocal_Pain', .03)], Hit_Back=[('Vocal_Pain', .03)], Hide=[('body:Automaton_State_KO_Start', .05)], Unhide=[('body:Automaton_State_KO_End', 0)],
    Spawn=[('body:Automaton_State_Deactivate_End', .1), tick(1.06)], Dazed_Start=[('body:Automaton_State_Dazed_Start', 0)], Dazed_End=[('body:Automaton_State_Dazed_End', 0)], Initiative=[('Vocal_Initiative', .1)], Die=[('Vocal_Death', .05), ('body:Automaton_State_Deactivate_Start', 1.)]))
c.attack('Jab', 'jab', .3, .62, ('Vocal_Attack', .08), swish(.3), ('React', .34), ('Cast', .42)); c.attack('Throw', 'throw', .45, .8, ('Vocal_Attack', .3), move(.1), ('React', .5), ('Cast', .585))
c.attack('Ram', 'ram', .36, .7, ('Vocal_Attack', .1), wings(.1), ('React', .42), ('Cast', .48)); c.attack('Order', 'order', .4, 2.2, ('mouth:Automaton_Recover', .4), tick(.4), tick(.9), ('Cast', 1.))
c.add('Takeoff', 'takeoff', 0, .4, wings(.05), ('React', .25), ('Cast', .35)); c.add('Rise', 'takeoff', .4); c.add('Fly', 'fly', 0, None, 'loop', wings(), wings(1.2)); c.add('Land', 'land', 0, None, ('Footstep_L', .4), ('Footstep_R', .4))
c.fill([('Skill_(Fly|JumpFlight).*Cast', 'Takeoff'), ('Skill_(Fly|JumpFlight).*(TakeOff|Ascend)', 'Rise'), ('Skill_(Fly|JumpFlight).*(Landing|Recover|Descend)|LOCO_(Fall|Thrown).*(End|Land)', 'Land'), ('Skill_(Fly|JumpFlight).*Loop|LOCO_(Fall|Thrown).*Loop|LOCO_Climb', 'Fly'),
    ('STAT_Sleep.*Start', 'Hide'), ('STAT_Sleep.*Loop', 'Hidden'), ('STAT_Sleep.*End', 'Unhide')], 'Jab')
for k in ('Jab', 'Throw', 'Ram', 'Order'): he.spell(c, k, k == 'Ram')
# the spear it throws is one of its own, the one in its hand waits under the floor until the arm is back
spear = ix('Dummy_R_Hand'); t, w, _ = c.clips['Throw']; w[t > .59, spear, 2, 3] -= 5000; c.clips['Throw_Recover'][1][:-3, spear, 2, 3] -= 5000

rest = he.rest; held = {f'Dummy_{s}_{k}_IK': (ix(f'{b}_{s}'), np.linalg.inv(rest[ix(f'{b}_{s}')]) @ rest[ix(f'Dummy_{s}_{k}_IK')]) for k, b in (('Foot', 'Ankle'), ('Hand', 'Wrist')) for s in 'LR'}
sheaths = [i for i, n in enumerate(sk.names) if n.startswith('Dummy_Sheath')]
away = np.diag([-1., 1, -1, 1]); away[2, 3] = -.9       # a spear that's put away hangs from a point 90 cm further up and the other way round
def helpers(w):
    """the points the game reads: hands and feet, where spells start, and it never puts the spear away"""
    w = w.copy()
    for i, n in enumerate(sk.names):
        if sk.parents[i] == 0 and n != 'Root_M': w[:, i] = rest[i]
    for n, (b, rel) in held.items(): r = rel.copy(); r[:3, 3] = 0; w[:, ix(n)] = w[:, b] @ r
    w[:, ix('Dummy_CastFX'), :3, 3] = w[:, ix('Eye_M'), :3, 3]; w[:, sheaths] = (w[:, spear] @ away)[:, None]
    w[:, 0] = np.eye(4); return w
he.moves(c.clips, c.slots, helpers, armed=['f6fa9d34-e804-4dd2-819b-5fbc9bcd8364', '32bbe70b-19ef-4ca2-9bc9-7beef24c06e0'])

like = g.E.fromstring(json.load(open(RES + 'characters.json', encoding='utf8'))['0a92990c-addc-4e52-80f3-8ef926ca7960'][2])      # the arcane tower's automaton
print('spawn', he.template('Compendium_Monodrone', like, parent='79d7d583-dead-45c0-9862-770fe5fb7d60', look=he.character(), stats='Compendium_Monodrone', race='318e4b03-b7b6-4851-a36d-56fb08f146aa', title='monodrone', level=4, stroll=.54, run=2.84, height=1.25, radius=.4, archetype='compendium_monodrone', loot=['Compendium_Monodrone'],
    statuses=['COMPENDIUM_MONODRONE_GUARD', 'COMPENDIUM_MONODRONE_LINE', 'COMPENDIUM_MONODRONE_BESIDE'], spells=['Target_Compendium_Monodrone_Jab', 'Projectile_Compendium_Monodrone_Throw', 'Target_Compendium_Monodrone_Ram', 'Shout_Compendium_Monodrone_Order', 'Projectile_Fly'],
    tags=['abadcad5-9229-4999-8c7a-cd557ff2c95c', 'fe2e65d3-a8de-45bf-a372-c339adec669e', '801bd716-0666-4dd5-b449-45ffa9a52a0f'], Equipment='EQP_Compendium_Monodrone', BloodSurfaceType='SurfaceOil', CanClimbLadders=False,
    voice=dict(Attack='Automaton_Antic', Pain='Automaton_Pain', Death='Automaton_Die_Front', Dodge='Automaton_Dodge', Initiative='Automaton_Skill_Multiattack_Antic')))
g.barks('Monodrone', [line.split(' = ')[0] for line in open('src/text.txt', encoding='utf-8') if line.startswith('say_')], [he.id('template', 'Compendium_Monodrone')])
print(len(c.clips), 'moves'); he.save()
