"""packs Creature Compendium: python build.py [creature...]  ->  ready/CreatureCompendium.pak, all of them without a word
python build.py --try only looks for mistakes, with a dry run (kit/dry.py) for the ones that aren't converted yet. Makes no pak
python build.py --try --released right after a release: from then on nothing in it may lose its id
Every creature brings its own things, so chats don't get in each other's way: v13/<name>/mod is what its ingame.py wrote, v13/<name>/src is by hand:
  stats.txt   stats, spells, statuses          text.txt    key = words, "@key" in the other files means that text
  loot.txt    treasure tables                  levels.txt  CompendiumClaw 1d6 8:2d6, dice that grow with its level
  ai_x.txt    how it fights, archetype compendium_x    code.lua    what stats can't do
  equipment.txt    what it carries, lists for Equipment= in its template
  places.txt  [id] name of its switch in the settings, then: level spot template x y z [faces=spot] [has=STATUS] [dead]
              [faction=word] a neutral group of its own, everyone with the same word sticks together   [lurks=POSE_STATUS called=@key] looks like something else until you're close. A _MASK status goes the same way
              [mmm=x,y,z] stands there instead when Many More Monsters is in, for spots right next to somebody of theirs. vue= is the same for Valkrana's Undead Encounters, kota= for Knowledge of the Ancients, dee= for Dynamic Extra Encounters
In stats.txt "@moves:Bite" is what ingame.py called Bite, "@effect:Name" an effect from there. In code.lua "@key" is a line to say, from gamefiles barks(). Talk.lua has Talk, Say and Near for it.
src/ here is what they share"""
import os, re, json, glob, shutil, struct, subprocess, sys
from xml.sax.saxutils import escape
sys.path.insert(0, 'kit/engine'); import gamefiles as g
sys.path.insert(1, '../tools'); import translate
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); V13 = os.path.dirname(HERE); TRY = '--try' in sys.argv; RELEASED = '--released' in sys.argv; sys.argv[1:] = [a for a in sys.argv[1:] if a not in ('--try', '--released')]; STAGE = HERE + ('/build/try/pak' if TRY else '/build/pak'); OUT = HERE + '/ready/CreatureCompendium.pak'; MODS, PUBLIC = f'{STAGE}/Mods/{g.MOD}', f'{STAGE}/Public/{g.MOD}'

def divine(*args):
    r = subprocess.run([g.DIVINE, '-g', 'bg3', *args], capture_output=True, text=True); said = r.stdout + r.stderr
    if r.returncode or 'FATAL' in said or 'ERROR' in said: sys.exit(said[-2000:])
def files(kind, at=STAGE): return [f'{d}/{f}'.replace('\\', '/') for d, _, names in os.walk(at) for f in names if f.endswith(kind)]
def read(path): return open(path, encoding='utf-8').read() if os.path.exists(path) else ''
def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f: f.write(text)
def lsx(path, build, region, inside): write(path, f'<?xml version="1.0" encoding="utf-8"?>\n<save><version major="4" minor="0" revision="9" build="{build}" lslib_meta="v1,bswap_guids" /><region id="{region}">{inside}</region></save>\n')
BIG = set()      # names in here keep their 4096 skins, the rest go in at 2048
halved = set()
def light(a, b):
    if TRY and a.lower().endswith(('.gr2', '.dds')): return open(b, 'wb').write(bytes(32))       # hundreds of MB nobody looks at
    skin = open(a, 'rb').read() if a.lower().endswith('.dds') and name not in BIG else b''
    if skin[12:20] != struct.pack('<2i', 4096, 4096): return shutil.copy2(a, b)
    top = 4096 * 4096 // {b'DXT1': 2, b'DXT5': 1}[skin[84:88]]; head = bytearray(skin[:128])       # the smaller sizes are in there already, so only the biggest one goes
    struct.pack_into('<3i', head, 12, 2048, 2048, top // 4); struct.pack_into('<i', head, 28, skin[28] - 1)
    open(b, 'wb').write(head + skin[128 + top:]); halved.add(os.path.basename(a))
def shrink(m):
    if m[3] not in halved: return m[0]
    halved.remove(m[3]); return m[1].replace('4096', '2048') + m[2]

shutil.rmtree(HERE + '/build', ignore_errors=True); shutil.copytree(HERE + '/src', STAGE)
who = sys.argv[1:] or sorted(os.path.basename(os.path.dirname(os.path.dirname(p))).replace('\\', '/') for p in glob.glob(V13 + '/*/src/stats.txt') if not re.search(r'_(next|body)[\\/]src', p))      # those are being reworked
raw = [n for n in who if os.path.exists(f'{V13}/{n}/ingame.py') and not os.path.exists(f'{V13}/{n}/mod')]
if TRY and raw: subprocess.run([sys.executable, '-B', HERE + '/kit/dry.py', *raw], env={**os.environ, 'KEEP': HERE + '/build/try'})       # without names it does all of them
text, sheet, loot, gear, dice, spots, switches, codes, sides = {}, '', '', '', '', [], [], [], []; keys = {}
entries = json.loads(read(f'{g.LARIAN}/stats.json')); entries.update({m[1]: [(re.search(r'\nusing "(\w+)"', e) or [0, None])[1], dict(re.findall(r'data "(\w+)" "(.*)"', e))] for f in glob.glob(V13 + '/*/src/stats.txt') if not re.search(r'_(next|body)[\\/]src', f)
    for e in re.split(r'\n(?=new entry)', read(f).replace('\r', '')) for m in [re.match(r'\s*(?:\[.*\n|#.*\n)*new entry "(\w+)"', e)] if m})
def field(name, key):
    while name in entries:
        if key in entries[name][1]: return entries[name][1][key]
        if entries[name][0] == name: return ''
        name = entries[name][0]
    return ''
def plain_last(sheet_name, xml):
    """when somebody walks off the game hits them with the last unarmed attack in the list, and if that one can't be used right then nothing happens. So one that always works goes last, a single hit if there is one"""
    skills = re.findall(r'[ \t]*<node id="Skill">.*?</node>\s*?\n', xml, re.S); names = [re.search(r'id="Skill" type="FixedString" value="(\w+)"', k)[1] for k in skills]
    blows = [n for n in names if 'MeleeUnarmedAttack' in field(n, 'SpellRoll')]
    good = [n for n in blows if not field(n, 'Cooldown') and 'HasStatus' not in field(n, 'TargetConditions') and 'Metal' not in field(n, 'TargetConditions')]
    if 'AttackOfOpportunity' not in field(sheet_name, 'Passives').split(';') or not blows: return xml
    if not good and any('MainMeleeWeapon' in field(n, 'SpellSuccess') for n in names): return xml      # it uses its weapon for that
    if not good: sys.exit(f'{sheet_name} has nothing to hit with when somebody walks off: {blows}')
    pick = sorted(good, key=lambda n: 'Cast2' in field(n, 'SpellRoll'))[0]; block = skills[names.index(pick)]; end = skills[-1]
    if TRY: print(f'  {sheet_name}: {pick}')
    return xml if block == end else xml.replace(block, '', 1).replace(end, end + block, 1)
for name in who:
    at = f'{V13}/{name}'; mod = f'{HERE}/build/try/{name}'; mod = mod if os.path.exists(mod) else at + '/mod'; mine = dict(line.split(' = ', 1) for line in read(at + '/src/text.txt').splitlines() if ' = ' in line); used = set(); title = ''.join(w.title() for w in name.split('_'))
    if not os.path.exists(mod): print(name, 'has no mod/ yet, run its ingame.py. Left out'); continue
    moves = json.loads(read(mod + '/moves.json') or '{}'); shutil.copytree(mod, STAGE, dirs_exist_ok=True, ignore=shutil.ignore_patterns('moves.json'), copy_function=light)
    def handle(k):
        if k not in mine: sys.exit(f'{name}: no text for @{k}')
        used.add(k); return 'h' + g.uid('text', name, k).replace('-', 'g')
    for f in files('.lsx', mod): write(STAGE + f[len(mod):], re.sub(r'("Height" type="int32" value="4096" />\s*<attribute id="Width" type="int32" value="4096")([^\0]{0,400}?"SourceFile"[^>]*/(\w+\.DDS)")', shrink, re.sub(r'(?<=")@(\w+)(?=")', lambda m: handle(m[1]), plain_last((re.search(r'id="Stats" type="FixedString" value="(\w+)"', read(f)) or [0, ''])[1], read(f)))))
    if halved: sys.exit(f'{name}: 2048 now, but the game gets told 4096: {sorted(halved)}')
    stats = re.sub(r'"@(moves|effect):(\w+)"', lambda m: '"' + (moves[m[2]] if m[1] == 'moves' else g.uid('effect', m[2])) + '"', read(at + '/src/stats.txt')); sheet += re.sub(r'(?<=")@(\w+)(?=")', lambda m: handle(m[1]) + ';1', stats).strip() + '\n\n'
    for f in glob.glob(at + '/src/ai_*.txt'): write(f'{PUBLIC}/AI/Archetypes/compendium_{os.path.basename(f)[3:]}', read(f))
    code = read(at + '/src/code.lua')
    if code: write(f'{MODS}/ScriptExtender/Lua/{title}.lua', re.sub(r'(?<=")@(\w+)(?=")', lambda m: handle(m[1]) and g.uid('bark', name, m[1]), code)); codes.append(title)
    loot += read(at + '/src/loot.txt').strip() + '\n'; gear += read(at + '/src/equipment.txt')
    bodies = {re.search(r'id="Name" type="LSString" value="(\w+)"', s)[1]: re.search(r'id="MapKey" type="FixedString" value="([\w-]{36})"', s)[1] for s in map(read, files('.lsx', mod)) if 'id="GameObjects"' in s}
    for line in read(at + '/src/levels.txt').splitlines():
        if line.strip(): series, first, *later = line.split(); dice += f'<node id="LevelMapSeries"><attribute id="Level1" type="LSString" value="{first}" />' + ''.join('<attribute id="Level%s" type="LSString" value="%s" />' % tuple(x.split(':')) for x in later) + f'<attribute id="Name" type="FixedString" value="{series}" /><attribute id="UUID" type="guid" value="{g.uid("levels", series)}" /></node>\n'
    for line in read(at + '/src/places.txt').splitlines():
        if line.startswith('['): group, say = line[1:].split('] ', 1); switches.append((group, say))
        elif line.strip() and line[0] != '#':
            level, spot, body, x, y, z, *more = line.split(); d = dict(name=f'{group}_{spot}', creature=group, level=level, what=bodies[body], x=float(x), y=float(y), z=float(z))
            for m in more:
                k, _, v = m.partition('=')
                if k not in ('faces', 'has', 'faction', 'dead', 'lurks', 'called', 'mmm', 'vue', 'kota', 'dee'): sys.exit(f'{name}: what is {m} in places.txt?')
                if k == 'faction' and v not in sides: sides.append(v)
                d[k] = g.uid('faction', v) if k == 'faction' else handle(v[1:]) if k == 'called' else f'{group}_{v}' if k == 'faces' else v.split(',') if k == 'has' else True if k == 'dead' else dict(zip('xyz', map(float, v.split(',')))) if k in ('mmm', 'vue', 'kota', 'dee') else v
            spots.append(d)
    for k, v in mine.items():
        if k in used: h = 'h' + g.uid('text', name, k).replace('-', 'g'); text[h] = v; keys[h] = f'{name}/{k}'
    if set(mine) - used: print(name, 'has texts nobody uses:', *sorted(set(mine) - used))

def lua(v): return '{ ' + ', '.join(f'{k} = {lua(x)}' for k, x in v.items()) + ' }' if isinstance(v, dict) else '{ ' + ', '.join(map(lua, v)) + ' }' if isinstance(v, list) else json.dumps(v)
write(f'{MODS}/ScriptExtender/Lua/Spots.lua', '-- from the places.txt of every creature\nreturn {\n' + ''.join(f'    {lua(s)},\n' for s in spots) + '}\n')
write(f'{MODS}/ScriptExtender/Lua/BootstrapServer.lua', ''.join(f'Ext.Require("{c}.lua")\n' for c in ['Words', 'Leave', 'Lurking', 'Talk', 'Eating', *codes, 'Places']))
write(f'{PUBLIC}/Stats/Generated/Data/Creatures.txt', sheet); write(f'{PUBLIC}/Stats/Generated/TreasureTable.txt', loot); gear and write(f'{PUBLIC}/Stats/Generated/Equipment.txt', gear)
lsx(f'{PUBLIC}/Levelmaps/LevelMapValues.lsx', 328, 'LevelMapValues', f'<node id="root"><children>\n{dice}</children></node>')
if sides:       # neutral to everybody, friends with each other. The game's own neutrals are enemies of anything evil, so say it for those two too
    own = [g.uid('faction', v) for v in sides]; big = ['cfb709b3-220f-9682-bcfb-6f0d8837462e', '64321d50-d516-b1b2-cfac-2eb773de1ff6']; pairs = [(a, b) for a in own for b in own + big] + [(b, a) for a in own for b in big]
    one = lambda name, **v: f'<node id="{name}">' + ''.join(f'<attribute id="{k}" type="{t}" value="{x}" />' for k, (t, x) in v.items()) + '</node>'; guid = lambda v: ('guid', v)
    lsx(f'{PUBLIC}/Factions/Factions.lsx', 3, 'FactionContainer', '<node id="root"><children>' + ''.join(one('Faction', Faction=('FixedString', f'Compendium_{v}'), ParentGuid=guid('cfb709b3-220f-9682-bcfb-6f0d8837462e'), UUID=guid(g.uid('faction', v))) for v in sides) + '</children></node>')
    lsx(f'{PUBLIC}/Factions/Relations.lsx', 3, 'FactionManager', '<node id="root"><children><node id="Relations"><children>' + ''.join(one('Relation', Source=guid(a), Target=guid(b), Value=('int32', 100 if a == b else 50)) for a, b in pairs) + '</children></node></children></node>')
box = lambda key, name, words: dict(Id=key, Name=name, Type='checkbox', Default=True, Description=words)
page = (dict(SchemaVersion=1, ModName='Creature Compendium', Optional=True, Tabs=[dict(TabId='creatures', TabName='Creatures', Settings=[
    box('place_creatures', 'Put the creatures in the world', 'New creatures show up in places that fit them, the next time you load a save or enter an area. Turning this off stops new ones from showing up. The ones already in your save stay where they are.'),
    box('give_xp', 'Creatures give XP', 'Turn this off if you get enough XP already. Works right away, also for the ones that are already in your save.'),
    *(box('place_' + k, say, f'Turn this off if you do not want to run into any. The ones already in your save stay where they are.') for k, say in sorted(switches, key=lambda s: s[1]))]),
    dict(TabId='leaving', TabName='Removing this mod', Settings=[dict(Id='take_out', Name='Take every creature out of this save', Type='event_button',
        Description='Do this before you uninstall the mod. All of its creatures disappear from the save you have open and no new ones show up in it. After that save the game and take the mod out. Other saves are not touched.',
        Options=dict(Label='Take them out', ConfirmDialog=dict(Title='Take every creature out?', Message='They are gone for good in this save, also the dead ones and what is still on them. Keep an older save if you are not sure.', ConfirmText='Take them out', CancelText='Keep them')))])]))
# what the scripts say, and the MCM page. Words.lua has the handles
says = dict(gone="They're all gone. Save the game now, then you can take the mod out.", gone_here="They're gone from this map. There are still some in [1]. Go there once and they disappear by themselves, then save the game and take the mod out.",
    both='[1] and [2]', host='Only the host can do this.', fighting='Finish the fight first.', no_save='Load the save you want to clean first.',
    WLD_Main_A='the Wilderness', CRE_Main_A='the Mountain Pass', SCL_Main_A='the Shadow-Cursed Lands', BGO_Main_A='Rivington', CTY_Main_A='the Lower City')
own = {**translate.labels('compendium', page), **{f'compendium/says.{k}': v for k, v in says.items()}}
if not sys.argv[1:]: translate.save(translate.HERE + '/compendium_page.json', json.dumps(own, indent=0, ensure_ascii=False))
for k, v in own.items(): text[translate.handle(k)] = v; keys[translate.handle(k)] = k
write(f'{MODS}/MCM_blueprint.json', json.dumps(page, indent=4))
write(f'{MODS}/ScriptExtender/Lua/Words.lua', '-- build.py writes this\nlocal WORDS = {\n' + ''.join(f'    {k} = "{translate.handle("compendium/says." + k)}",\n' for k in says) + '}\n\nfunction Words(key, ...)\n    local said = Ext.Loca.GetTranslatedString(WORDS[key])\n    for i, word in ipairs({ ... }) do said = said:gsub("%[" .. i .. "%]", word) end\n    return said\nend\n')

# spells and statuses that don't exist, and Lua that doesn't load
known = set(re.findall(r'(?:new (?:entry|equipment)|data "StackId") "(\w+)"', '\n'.join(map(read, files('.txt', f'{PUBLIC}/Stats'))))); named = r'\b(?:Target|Shout|Zone|Projectile|Rush|EQP)_Compendium_\w+|\bCOMPENDIUM_\w+|\bCompendium_\w+'
lost = {n for f in files('.lsx') + files('.lua') + files('.txt', f'{PUBLIC}/Stats/Generated/Data') for n in re.findall(named, read(f))} - known - set(re.findall(r'treasuretable "(\w+)"', loot)) - {n for f in files('.lsx') for n in re.findall(r'id="(?:Name|Faction)" type="\w+" value="(\w+)"', read(f))}
lost -= {os.path.basename(f)[:-4] for f in files('.DDS')}
if sys.argv[1:]: lost -= set(re.findall(named, '\n'.join(map(read, files('.lua', HERE + '/src')))))      # only a few of them, but the shared scripts name others too
lost -= {n for n in lost for f in files('.lua') if re.search(rf'"{n}_?" \.\.', read(f)) and any(k.startswith(n) for k in known)}      # Lua puts the end on some of them itself
# the game stays quiet about a wrong name of its own too, so look those up as well
theirs, heard = (json.loads(read(f'{g.LARIAN}/{f}.json')) for f in ('stats', 'sounds')); icons = {v[1].get('Icon') for v in theirs.values()} | {os.path.basename(f)[:-4] for f in files('.DDS')}
fixed = {k: {x for v in theirs.values() for x in str(v[1].get(k, '')).split(';')} for k in ('HitAnimationType', 'StatusGroups', 'StillAnimationType', 'StillAnimationPriority', 'TickType', 'RemoveEvents', 'VerbalIntent', 'SpellFlags', 'StatusPropertyFlags', 'StatusType')}
for f in files('.txt', f'{PUBLIC}/Stats/Generated/Data'):
    said = read(f); there = lambda n: n in theirs or n in known or n.startswith('SG_')
    lost |= {n for n in re.findall(r'using "(\w+)"', said) + re.findall(r"(?:ApplyStatus|RemoveStatus|HasStatus)\((?:(?:SELF|SWAP|TARGET), *)?'?([A-Z]\w+)", said) + [x for v in re.findall(r'data "(?:Passives|PersonalStatusImmunities)" "([^"]*)"', said) for x in v.split(';')] if n and not there(n)}
    lost |= {f'{k} {x}' for k, v in re.findall(r'data "(\w+)" "([^"]*)"', said) if k in fixed for x in v.split(';') if x not in fixed[k]}
    lost |= {n for n in re.findall(r'data "Icon" "(.+?)"', said) if n not in icons} | {n for n in re.findall(r'data "\w*Sound\w*" "(\w+)"', said) if n not in heard}
lost |= set(re.findall(r'"T_(\w+)"', loot)) - set(re.findall(r'treasuretable "(\w+)"', loot)) - set(read(g.LARIAN + '/treasure.txt').split())
lost |= {n for n in re.findall(r'"I_(\w+)"', loot) if n not in theirs} | {n for f in files('.lsx') for n in re.findall(r'id="Skill" type="\w+" value="(\w+)"', read(f)) if n not in theirs and n not in known}
if lost: sys.exit(f'not in the stats: {sorted(lost)}')
# "1,4" is still one thing, the second number only counts against other options
flat = [m for m in re.findall(r'new subtable "([^"]+)"', loot) if len({x.split(',')[0] for x in m.split(';')}) == 1 and m.split(',', 1)[1] != '1']
if flat: sys.exit(f'loot amounts that always give the same: {flat}')
pay = subprocess.run([sys.executable, '-B', HERE + '/kit/rewards.py'], capture_output=True, text=True)
if pay.returncode: sys.exit(pay.stdout + pay.stderr)
# one file, because the game reads several in any order and a parent it hasn't read yet leaves the child empty
seen, early = set(), []
for name, parent in re.findall(r'new entry "(\w+)"\ntype "\w+"\n(?:using "(\w+)")?', sheet):
    if parent in known and parent not in seen: early.append(f'{name} before {parent}')
    seen.add(name)
if early: sys.exit(f'children before their parents: {early}')
# the AI never casts a spell without a move, and says nothing about it
still = [m[0] for f in files('.txt', f'{PUBLIC}/Stats/Generated/Data') for m in re.findall(r'new entry "(\w+)"\ntype "SpellData"\n(.*?)(?=\nnew |\Z)', read(f), re.S) if 'using "' not in m[1] and '"SpellAnimation"' not in m[1]]
if still: sys.exit(f'no SpellAnimation: {still}')
# our jumps go up on the spot, from further away they bite the air
jumps = [name for name, reach in re.findall(r'new entry "(Target_\w+_(?:Leap|Pounce|Dive|Lunge))"\n(?:(?!new entry).*\n)*?data "TargetRadius" "([\d.]+)"', sheet) if float(reach) > 1.5]
if jumps: sys.exit(f'jumps with a reach over 1.5: {jumps}')
for f in files('.lua'):        # luac here is 5.1, it doesn't know //
    r = subprocess.run(['luac', '-p', '-'], input=read(f).replace('//', '/'), capture_output=True, text=True, encoding='utf-8')
    if r.returncode: sys.exit(f'{f}: {r.stderr}')

# a save only knows a creature by its ids, so what was out once has to stay
def ids(at):
    said = '\n'.join(map(read, files('.lsx', at) + files('.txt', at)))
    return {x for look in (r'id="(?:ID|MapKey|UUID)" type="\w+" value="([0-9a-f-]{36})"', r'new (?:entry|treasuretable|equipment) "(\w+)"', r'\bh[0-9a-f]{8}(?:g[0-9a-f]{4}){3}g[0-9a-f]{12}\b') for x in re.findall(look, said)}
if not sys.argv[1:]:
    gone = set(read(HERE + '/released.txt').split()) - ids(STAGE)
    if gone: sys.exit(f'{len(gone)} ids from the last release are gone, saves with those creatures would break: {sorted(gone)[:12]}')
    if RELEASED: write(HERE + '/released.txt', '\n'.join(sorted(ids(STAGE))) + '\n')

if TRY: shutil.rmtree(HERE + '/build'); print(len(who), 'creatures,', len(spots), 'spots, no mistakes found'); sys.exit()

# the game only finds pictures that are listed with their size
gui = f'{MODS}/GUI'; listed = ''
for f in files('.DDS', gui):
    head = open(f, 'rb').read(32); high, wide, mips = (int.from_bytes(head[i:i + 4], 'little') for i in (12, 16, 28))
    listed += f'<node id="Object"><attribute id="MapKey" type="FixedString" value="{f[len(gui) + 1:-4]}.png" /><children><node id="entries"><attribute id="h" type="int16" value="{high}" /><attribute id="mipcount" type="int8" value="{mips}" /><attribute id="w" type="int16" value="{wide}" /></node></children></node>'
if listed: lsx(gui + '/metadata.lsx', 319, 'config', f'<node id="config"><children><node id="entries"><children>{listed}</children></node></children></node>')

xml = STAGE + '/Localization/English/CreatureCompendium.xml'; write(xml, '<?xml version="1.0" encoding="utf-8"?>\n<contentList>\n' + ''.join(f'  <content contentuid="{k}" version="1">{escape(v)}</content>\n' for k, v in text.items()) + '</contentList>\n')
divine('-a', 'convert-loca', '-s', xml, '-d', xml[:-4] + '.loca'); os.remove(xml)
for lang in [*translate.LANGS, *translate.SAME]:
    words = translate.text_for(lang); there = {h: words[k] for h, k in keys.items() if h in text and k in words}
    if len(there) < len(text): print(f'{lang}: {len(text) - len(there)} texts still in English')
    if there: xml = f'{STAGE}/Localization/{lang}/CreatureCompendium.xml'; write(xml, translate.loca(there)); divine('-a', 'convert-loca', '-s', xml, '-d', xml[:-4] + '.loca'); os.remove(xml)
for f in files('.lsx'):
    if not f.endswith(('/meta.lsx', '/LevelMapValues.lsx', '/Factions.lsx', '/Relations.lsx')): divine('-a', 'convert-resource', '-s', f, '-d', f[:-4] + '.lsf'); os.remove(f)
os.makedirs(HERE + '/ready', exist_ok=True); divine('-a', 'create-package', '-s', STAGE, '-d', OUT, '-c', 'lz4hc')
r = subprocess.run([sys.executable, '-I', V13 + '/tools/lua-globals.py', f'{MODS}/ScriptExtender/Lua'], capture_output=True, text=True); print(r.stdout + r.stderr, end='')
shutil.rmtree(HERE + '/build'); print(', '.join(who), '->', OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB,', len(spots), 'spots')
