# Creature Compendium

Source for Creature Compendium, a Baldur's Gate 3 mod that puts 37 kinds of D&D monsters in the world that you don't get to meet in the game. Needs Script Extender, MCM is optional.

Every creature has its own folder. In `src`:

- `stats.txt` stats, spells and statuses
- `loot.txt` what it drops
- `places.txt` where it stands, one line per spot
- `text.txt` every name and description, `@key` in the other files points here
- `ai_*.txt` how it picks its attacks
- `code.lua` for what stats can't do

`ingame.py` next to it hooks the model and its animations up to the game's skeletons and animation sets.

`compendium/src` is the Lua they all share: placing them, the ones that hide until you're close, talking. `compendium/build.py` puts everything together, checks it against the game's own stats and packs it with LSLib's Divine (set `DIVINE` to your Divine.exe). `compendium/kit/rewards.py` works out what each one pays in XP and gold and stops the build when that's too much for its level.

The models, skins and animations aren't in here, they're close to 1 GB and in the pak anyway. So this won't build a full pak by itself, it's for looking up how something works or for taking parts of it.

The code is MIT licensed, see LICENSE. If you want to use something from here in your own mod, go for it no need to ask. The creatures themselves are from Dungeons & Dragons:

Creature Compendium is unofficial Fan Content permitted under the Fan Content Policy. Not approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. ©Wizards of the Coast LLC.
