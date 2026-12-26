# the roper in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, json, numpy as np
sys.path[:0] = [os.getcwd(), '../compendium/kit/engine']
import gamefiles as g, skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; at = lambda n: tuple(sk.REST[sk.names.index(n), :3, 3])
bones = g.Bones.of(sk, 2800, dict(Dummy_BodyFX=('Body2', (0, 0, 900)), Dummy_ChestFX=('Body3', (0, 0, 1350)), Dummy_StatusFX=('Body3', (0, 0, 1200)), Dummy_MouthFX=('Body3', (0, 330, 1185)), Dummy_CastFX=('Body3', (0, 330, 1185)),
    Dummy_HeadFX=('Head', at('Eye')), Dummy_R_HandFX=('RopeR1_16', at('RopeR1_16')), Dummy_L_HandFX=('RopeL1_16', at('RopeL1_16'))))
he = g.Creature('ROPER', bones, dict(head='Head')); he.skeleton()
he.mesh({i: (n, he.skin(n, fresh='textures' in do, **more)) for i, (n, more) in enumerate((('Body', {}), ('Head', {}), ('Eye', dict(base='CHAR_BASE_GM', glow=1.5))))}, again='model' in do)

rock = lambda t, long='Medium': (f'body:ElementalEarth_Foley_General_{long}', t); rope = lambda t, side='right': (f'{side}:Dark_Vine_Tentacle_Foley_Antic', t); wet = lambda t: ('mouth:Mimic_Antic', t); throw = lambda t, side='right': (f'{side}:CrSpell_Cast_AdhesiveWhip', t)
c = g.Clips(np.load('game/anims.npz'), {}, bones.whole)
c.usual(['wipe', 'pick', 'yawn', 'feel'], dict(dodge='brace', spawn='ambush', unhide='ambush', initiative='roar'), dict(
    Idle=[('mouth:Mimic_Idle_Peace_Random_01', 5.)], Wipe=[rope(.4)], Pick=[rope(.4, 'left'), wet(1.), wet(3.1)], Yawn=[('mouth:ElementalEarth_Voice_State_Start', .9)], Feel=[rope(.5), rope(1.7, 'left'), rock(3.7, 'Short')],
    Ready=[('mouth:Mimic_Idle_Combat_Random_01', .4)], Walk=[rock(.3, 'Long'), rope(.2), rope(1.9, 'left')], Run=[rock(.2), rock(1.56), rope(.1), rope(1.4, 'left')], Dodge=[('Vocal_Dodge', .05), rock(.1)],
    Hit=[('Vocal_Pain', .05), ('body:Amb_PS_Mineral_Rock_Debris_A', .05)], Hit_Back=[('Vocal_Pain', .05), ('body:Amb_PS_Mineral_Rock_Debris_A', .05)], Hide=[rock(.4), rope(1.)], Unhide=[rock(.05), ('Vocal_Shout', .5)], Spawn=[rock(.05), ('Vocal_Initiative', .5), rope(.4), rope(.5, 'left')],
    Initiative=[('Vocal_Initiative', .5), rock(.3, 'Long')], Die=[('Vocal_Death', .1), rock(2.2, 'Long'), ('body:Amb_PS_Dungeon_Rock_Fall_A', 3.1)], Get_Up=[rock(0, 'Long')]))
c.attack('Lash', 'lash', .27, .62, ('Vocal_Attack', .1), throw(.22), ('React', .35), ('Cast', .4)); c.attack('Haul', 'haul', .38, 1.25, ('Vocal_Attack', .15), throw(.36), ('React', .55), ('Cast', .78), rock(.86))
c.attack('Flurry', 'flurry', .27, 1.6, ('Vocal_Attack', .1), throw(.2, 'left'), throw(.46), throw(.72, 'left'), throw(.98), throw(1.26, 'left'), ('React', .5), ('Cast', .58)); c.attack('Slam', 'slam', .55, .95, ('Vocal_Attack', .3), rock(.2), ('React', .68), ('Cast', .74), ('body:CrSpell_Impact_Slam', .74))
c.attack('Reel', 'reel', .27, 1.7, throw(.25, 'left'), ('Cast', 1.), rock(1.), rope(1.3, 'left')); c.clips['Reel_Recover'] = (*c.ease(c.clips['Reel'][1][-1], c.pose('ready'), .7), [])      # what follows is the swallowing, nobody's in its mouth here
c.attack('Bite', 'bite', .32, .66, ('Vocal_Attack', .1), wet(.3), ('React', .42), ('Cast', .5)); c.attack('Regrow', 'regrow', 1.5, 2.4, wet(.5), ('body:Giant_Vine_Tentacle_Foley_Spawn', 1.5), ('Cast', 2.1))
c.fill([('STAT_Sleep.*Start', 'Hide'), ('STAT_Sleep.*Loop', 'Hidden'), ('STAT_Sleep.*End', 'Unhide')], 'Lash')
for k in ('Lash', 'Haul', 'Flurry', 'Slam', 'Reel', 'Bite', 'Regrow'): he.spell(c, k)
he.pose(c, 'Hidden', 'Spawn'); he.moves(c.clips, c.slots)

like = g.E.fromstring(json.load(open(g.LARIAN + '/characters.json', encoding='utf8'))['4f694363-716d-48be-bb05-bfcf558a081f'][2])      # the mimic
print('spawn', he.template('Compendium_Roper', like, parent='a0fd95e9-a8cc-4dc6-91bf-96c6f46014f0', look=he.character(), stats='Compendium_Roper', race='31e1a2fe-0322-4540-95c3-9a28ad7fb202', title='roper', level=5, stroll=.59, run=1.84, height=2.8, radius=.8, archetype='compendium_roper', loot=['Compendium_Roper'],
    spells=[k + '_Compendium_Roper_' + n for k, n in (('Target', 'Lash'), ('Target', 'Haul'), ('Zone', 'Flurry'), ('Zone', 'Slam'), ('Shout', 'Reel'), ('Target', 'Bite'), ('Shout', 'Regrow'))], tags=['90101158-141e-4896-8e60-f8db03f6dde3', '693d950b-2617-43ac-8e3c-2ff5fda7f956', 'fe2e65d3-a8de-45bf-a372-c339adec669e'], CanClimbLadders=False,
    voice={k: f'ElementalEarth_Voice_{v}' for k, v in dict(Attack='Attack', Pain='Pain', Death='Death', Dodge='Dodge', Initiative='Initiative', Shout='State_End', Spawn='Utility_Spawn', Victory='Victory').items()}))
print(len(c.clips), 'moves'); he.save()
