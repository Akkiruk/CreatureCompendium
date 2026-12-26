# the quaggoth in the game's formats, into mod/: python ingame.py [model] [textures] [moves], everything without a word
import sys, os, numpy as np
sys.path.insert(0, '../compendium/kit/engine'); import gamefiles as g
sys.path.insert(0, os.getcwd()); import skeleton as sk
do = sys.argv[1:] or ['model', 'textures', 'moves']; ix = sk.names.index
he = g.Creature('QUAGGOTH', sk, dict(head='Head_M')); he.skeleton(); he.dress(do, Body={}, Head={}, Eye=dict(glow=1.2), Fur=dict(cut=True))

huff = lambda t, n=1: (f'mouth:Werewolf_Idle_Random_Peace_0{n}', t); thud = lambda t: ('body:CrSpell_Impact_Fist', t)
c = g.Clips(np.load('game/anims.npz'), {})
c.usual(['listen', 'scratch', 'eat', 'kneel'], dict(initiative='enrage'), dict(
    Idle=[huff(2.)], Listen=[huff(1.4, 2)], Scratch=[huff(.5, 3)], Eat=[('mouth:Ettercap_CUST_Eating_Chewing_Loop_01', 1.), ('mouth:Ettercap_CUST_Eating_Chewing_Loop_01', 3.4)], Kneel=[huff(3., 2)], Ready=[('mouth:Werewolf_Idle_Random_Combat_02', .3)],
    Wake=[('mouth:Werewolf_State_End', .2)], Initiative=[('mouth:Werewolf_Skill_Roar', 3.1)], Die=[('Vocal_Death', .1), ('body:Movement_Bodyfall_Impact', 3.6)]), feet=(ix('Toes_L'), ix('Toes_R')))
c.blow('Rake', 'rake', .42, .76, more=[('right:CrSpell_Cast_Claw', .34)]); c.blow('Pound', 'pound', .3, .92, 1.46, end=1.9, more=[thud(.62), thud(1.2)])
c.blow('Bite', 'bite', .46, end=2.); c.blow('Throw', 'throw', 1.67, start=.35, end=2., more=[('right:Movement_Character_Thrown_Pickup', .47), ('Vocal_Shout', 1.5)])
c.blow('Enrage', 'enrage', 3.3, start=3., end=4.3, shout=0, more=[('mouth:Werewolf_Antic', 1.2), ('mouth:Werewolf_Skill_Roar', 3.2)])
c.fill(main='Rake')
for k in ('Rake', 'Pound', 'Throw', 'Bite'): he.spell(c, k, True)
he.spell(c, 'Enrage'); he.moves(c.clips, c.slots, he.follow())

he.being('big', 'humanoid', 'Humanoid', 4, dict(Target='Rake Pound Throw Bite', Shout='Enrage'), 'HUMANOID MONSTER', 'Werewolf', stroll=.82, run=4.62, radius=.6)
print(len(c.clips), 'moves'); he.save()
