# the grell in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, json, numpy as np
sys.path[:0] = [os.getcwd(), '../compendium/kit/engine']
import gamefiles as g, skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; at = lambda n: tuple(sk.REST[sk.names.index(n), :3, 3]); ropes = sorted({n[4:6] for n in sk.names if n.startswith('Rope')}); last = lambda r: max(n for n in sk.names if n.startswith('Rope' + r))
bones = g.Bones.of(sk, 2350, dict(Dummy_BodyFX=('Brain', at('Brain')), Dummy_ChestFX=('Brain', at('Brain')), Dummy_StatusFX=('Brain', at('Brain')), Dummy_MouthFX=('Brain', at('BeakLow')), Dummy_CastFX=('Brain', at('BeakLow')), Dummy_HeadFX=('Brain', at('Brain')),
    Dummy_R_HandFX=(last('R1'), at(last('R1'))), Dummy_L_HandFX=(last('L1'), at(last('L1')))))
he = g.Creature('GRELL', bones, dict(head='Brain')); he.skeleton()
he.mesh({i: (n, he.skin(n, fresh='textures' in do)) for i, n in enumerate(('Body', 'Head'))}, again='model' in do)

clack = lambda t: ('mouth:Hook_Horror_Clawed_Scuffs', t); hum = lambda t=.0, k='Walk': (f'body:Scrying_Eye_LOCO_{k}', t); rope = lambda t, side='right': (f'{side}:Dark_Vine_Tentacle_Foley_Antic', t); sting = lambda t, side='right': (f'{side}:CrSpell_Cast_Tentacle', t)
c = g.Clips(np.load('game/anims.npz'), {}, bones.whole)
c.usual(['chatter', 'preen', 'sense'], dict(initiative='screech'), dict(
    Idle=[('mouth:Cloaker_Idle_Random_Peace_02', .5)], Chatter=[clack(.34), clack(1.26), clack(1.74)], Preen=[rope(.4), clack(2.)], Sense=[hum(.35), clack(2.2), clack(3.04)], Ready=[('mouth:Hook_Horror_Idle_Random_Combat', .2)], Walk=[hum()], Run=[hum(0, 'Run')],
    Dodge=[('Vocal_Dodge', .05)], Hit=[('Vocal_Pain', .05)], Hit_Back=[('Vocal_Pain', .05)], Hide=[rope(.2)], Unhide=[rope(.1), rope(.2, 'left')], Spawn=[hum(.1, 'Run'), ('Vocal_Initiative', .75), clack(1.56)], Initiative=[('Vocal_Initiative', .5)], Die=[('Vocal_Death', .1), ('body:CrSpell_Impact_Slam', 2.9)]))
c.attack('Flurry', 'flurry', .2, 1.5, ('Vocal_Attack', .1), sting(.15, 'left'), sting(.4), sting(.65, 'left'), sting(.9), ('React', .24), ('Cast', .28), ('Cast2', .54), ('Cast3', 1.03))
c.attack('Sting', 'sting', .7, 1.12, ('Vocal_Attack', .4), rope(.3), sting(.72), ('React', .76), ('Cast', .82)); c.attack('Bite', 'bite', .3, .72, ('Vocal_Attack', .1), clack(.3), ('React', .42), ('Cast', .48))
c.attack('Screech', 'screech', .42, 1.55, ('mouth:Cloaker_Skill_Moan_Attack', .5), ('Vocal_Initiative', .52), ('Cast', .7))
c.fill(main='Flurry')
for k in ('Flurry', 'Sting', 'Bite', 'Screech'): he.spell(c, k)
he.moves(c.clips, c.slots)

like = g.E.fromstring(json.load(open(g.LARIAN + '/characters.json', encoding='utf8'))['319efbbe-f9f3-4584-804e-3e17d47d1136'][2])      # the spectator, it hangs in the air the same way
print('spawn', he.template('Compendium_Grell', like, parent='2751f474-424e-4693-85dc-cb5bebbba259', look=he.character(), stats='Compendium_Grell', race='4bd6dcba-b21c-4d83-90fe-21bf84ecd50b', title='grell', level=5, stroll=1.2, run=4.5, height=2.3, radius=.7, archetype='compendium_grell', loot=['Compendium_Grell'], statuses=['COMPENDIUM_GRELL_FEEL'],
    spells=['Target_Compendium_Grell_Flurry', 'Target_Compendium_Grell_Sting', 'Target_Compendium_Grell_Bite', 'Shout_Compendium_Grell_Screech', 'Projectile_Jump_Spectator'], tags=['f6fd70e6-73d3-4a12-a77e-f24f30b3b424', '90101158-141e-4896-8e60-f8db03f6dde3', '801bd716-0666-4dd5-b449-45ffa9a52a0f', '693d950b-2617-43ac-8e3c-2ff5fda7f956'], CanClimbLadders=False,
    voice=dict(Attack='Hook_Horror_Voice_Attack', Pain='Hook_Horror_Voice_Pain', Death='Hook_Horror_Voice_Death', Dodge='Hook_Horror_Dodge', Initiative='Hook_Horror_Initiative')))
print(len(c.clips), 'moves'); he.save()
