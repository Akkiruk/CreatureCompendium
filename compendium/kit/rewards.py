"""what every creature pays: level, health, XP and what its loot is worth in gold, worked out from the game's own tables
rewards.py            all of them, says which ones pay too much or too little
rewards.py game       the game's own tables, gold per level, to pick from
In the game most monsters carry nothing or a few coins, elites up to about 170, minibosses about 260 plus gear. A gem is 28 gold in act 1 and 117 in act 3"""
import os, re, sys, glob, collections, xml.etree.ElementTree as E
import vanilla
HERE = os.path.dirname(os.path.abspath(__file__)); V13 = os.path.dirname(os.path.dirname(HERE)); KEEP = HERE + '/larian/rewards/'
FILES = ['Stats/Generated/TreasureTable.txt', 'Stats/Generated/Data/Object.txt', 'Stats/Generated/Data/Character.txt', 'Levelmaps/ExperienceRewards.lsx']
MOST = dict(Pack=5, Combatant=10, Elite=20, Miniboss=55, Boss=85)      # gold per level, that's where the game's own end up. Bosses at least half
LEVELS = [10, 13, 16, 20, 25, 32, 45, 60, 80, 100, 120, 150]
WORTH = {'f2e027f7-e7bf-475e-9143-44c8bf5a5d40': 2.8, '560798f9-9c28-4c8d-be75-ad81c613b91f': .27}      # gems, rare ingredients
tables, stats, xp, kinds = {}, {}, {}, collections.defaultdict(list)

def read(path): return open(path, encoding='utf8', errors='replace').read().replace('\r', '') if os.path.exists(path) else ''
def add_tables(text):
    for block in re.split(r'(?=^new treasuretable )', text, flags=re.M):
        name = re.match(r'new treasuretable "([^"]+)"', block)
        if not name: continue
        rows = tables[name[1]] = []
        for part in block.split('new subtable ')[1:]:
            low, high = (re.search(rf'{k} "(\d+)"', part) for k in ('StartLevel', 'EndLevel'))
            rows.append((re.findall(r'(-?\d+),(\d+)', part.split('\n')[0]), int(low[1]) if low else 0, int(high[1]) if high else 99, [(n, int(w)) for n, w in re.findall(r'object category "([^"]*)",(\d+)', part)]))
def add_stats(text):
    for name, parent, data in re.findall(r'new entry "([^"]+)"\s*\ntype "\w+"\s*\n(?:using "([^"]+)"\s*\n)?((?:data [^\n]*\n?)*)', text):
        was = stats.get(name, ('', {})); mine = dict(re.findall(r'data "([^"]+)" "([^"]*)"', data))
        stats[name] = (was[0], {**was[1], **mine}) if parent == name else (parent, mine)
def get(name, what):
    while name in stats:
        if what in stats[name][1]: return stats[name][1][what]
        name = stats[name][0]
def game():
    for pak in vanilla.RULES:
        for path in vanilla.listed(pak):
            if path.endswith(tuple(FILES)) and '/Honour/' not in path and not os.path.exists(KEEP + path): vanilla.divine('-a', 'extract-package', '-s', f'{vanilla.GAME}{pak}.pak', '-d', KEEP, '-x', '*' + path)
    for mod in ('Shared', 'SharedDev', 'Gustav', 'GustavDev', 'GustavX'):
        at = f'{KEEP}Public/{mod}/'; add_tables(read(at + FILES[0])); add_stats(read(at + FILES[1])); add_stats(read(at + FILES[2]))
        if os.path.exists(at + FILES[3]):
            for node in E.parse(at + FILES[3]).iter('node'):
                a = {x.get('id'): x.get('value') for x in node.findall('attribute')}
                if 'UUID' in a: xp[a['UUID']] = a
    for name in stats:
        for kind in (get(name, 'ObjectCategory') or '').split(';'): kinds[kind].append(name)
def price(name):
    if float(get(name, 'ValueOverride') or 0) > 0: each = float(get(name, 'ValueOverride'))
    elif get(name, 'ValueUUID') == '91696f37-5a03-4f10-b636-2e5e2096a594': each = 1
    else: each = LEVELS[min(12, int(get(name, 'ValueLevel') or 1)) - 1] * WORTH.get(get(name, 'ValueUUID'), 1.4) * float(get(name, 'ValueScale') or 1)
    return each * (float(get(name, 'MinAmount') or 1) + float(get(name, 'MaxAmount') or 1)) / 2
def thing(name, level):
    if name.startswith('T_'): return worth(name[2:], level)
    if name.startswith('I_'): return price(name[2:])
    fit = [n for n in kinds[name] if float(get(n, 'MinLevel') or 1) <= level] or kinds[name]
    return sum(map(price, fit)) / max(1, len(fit))
def worth(table, level):
    total = 0
    for drops, low, high, things in tables.get(table, []):
        often = sum(int(w) for _, w in drops); weights = sum(w for _, w in things)
        if low <= level <= high and often and weights: total += sum(int(n) * int(w) for n, w in drops) / often * sum(w * thing(n, level) for n, w in things if w) / weights
    return total

if __name__ == '__main__':
    game()
    if 'game' in sys.argv:
        for name in sorted(tables):
            if re.match(r'(Gold|Valuables|Exploration)_', name): print(f'{name:36}', '  '.join(f'L{l} {worth(name, l):.0f}' for l in (3, 5, 7, 10, 12)))
        sys.exit()
    wrong, carries = [], {}
    for name in sorted(os.listdir(V13)):
        if name.endswith(('_next', '_body')) or not os.path.exists(f'{V13}/{name}/src/stats.txt'): continue
        for f in glob.glob(f'{V13}/{name}/mod/Public/*/RootTemplates/*.lsx'):
            said = read(f); stat = re.search(r'id="Stats"[^>]*value="(\w+)"', said)
            if stat: carries[stat[1]] = re.findall(r'<attribute id="Object"[^>]*value="(\w+)"', ''.join(re.findall(r'<node id="TreasureItem">.*?</node>', said, re.S)))
        add_tables(read(f'{V13}/{name}/src/loot.txt')); text = read(f'{V13}/{name}/src/stats.txt'); add_stats(text)
        for who in re.findall(r'new entry "(Compendium_\w+)"\ntype "Character"', text):
            level = int(get(who, 'Level')); pay = xp.get(get(who, 'XPReward') or '', {}); kind = pay.get('Name', 'nothing')
            if who not in carries: continue
            gold = sum(worth(t, level) for t in carries[who])
            odd = '' if kind == 'nothing' else 'too much' if gold > MOST.get(kind, 5) * level else 'too little' if kind in ('Miniboss', 'Boss') and gold < MOST[kind] * level / 2 else ''
            print(f"{who[11:]:20} level {level:2}  {get(who, 'Vitality'):>4} HP  {kind:10}{pay.get(f'Level{level}', 0):>5} XP {gold:6.0f} gold  {odd}"); wrong += [who] * bool(odd)
    sys.exit(f'look at these: {wrong}' if wrong else 0)
