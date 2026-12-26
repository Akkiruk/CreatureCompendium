# the game's viper with moves of ours, theirs only ever coils up and sits there: python ingame.py
import sys, os
sys.path[:0] = [os.getcwd(), '../compendium/kit/engine']
import gamefiles as g, borrowed, anims
he = borrowed.creature('VIPER', anims.sk, 'a0510a19-a986-0625-e1ab-306b101c97b0')
hiss = lambda t: ('mouth:Dilophosaurus_Idle_Random_Combat', t)
c = g.Clips(anims.make(), {})
c.usual(['look'], {}, dict(
    Look=[hiss(2.6)], Ready=[hiss(.4)], Hit=[('Vocal_Pain', .05)], Hit_Back=[('Vocal_Pain', .05)], Dodge=[('Vocal_Dodge', .05)], Spawn=[('Vocal_Initiative', .9)], Initiative=[('Vocal_Initiative', .2)], Die=[('Vocal_Death', .05), ('body:CrSpell_Impact_Slam', 1.45)]))
c.attack('Bite', 'bite', .36, .7, ('Vocal_Attack', .3), ('React', .42), ('Cast', .5))
c.fill(main='Bite'); he.spell(c, 'Bite'); he.moves(c.clips, c.slots)

look = borrowed.looks(he, open('../compendium/kit/larian/Snake/look.xml', encoding='utf-8-sig').read(), 'Viper', ['62d007d3-cc86-47e3-aada-1ace63c8fd14', 'b07225fe-e95e-a0f5-7d26-781fa43e1086'], '8fad0f89-d2f3-92f0-a666-86224e3f657c', he.skel)
voice = {k: 'Gremishka_' + k for k in ('Attack', 'Pain', 'Death', 'Dodge', 'Initiative')}
print('spawn', g.animal('Compendium_Viper', 'e0ff3383-6f2c-47b0-a989-bdf8b1c2b554', 'Compendium_Viper', level=3, spells=['Target_Compendium_Viper_Bite'], loot=['Compendium_Viper'], stroll=.76, run=2.6, CharacterVisualResourceID=look, AnubisConfigName='DefaultMonster', Archetype='melee',
    CanFight=True, IsLootable=True, SpotSneakers=True, IsInspector=False, **{f'Vocal{k}ResourceID': g.sound(v) for k, v in voice.items()}))
print(len(c.clips), 'moves'); he.save()
