"""texts and translations of the mods without a Lang folder, and of every MCM page: python translate.py collect | check | write
collect puts all the English in translations/en.json, a translation is translations/<Language>.json with the same keys.
write puts the labels of the MCM pages and the loca files in place. Creature Compendium does its own in build.py, with text_for() and labels()"""
import glob, html, json, os, re, sys, uuid
V13 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/'); HERE = V13 + '/translations'
LANGS = 'BrazilianPortuguese Chinese ChineseTraditional French German Italian Japanese Korean Polish Russian Spanish Turkish Ukrainian'.split()
SAME = {'LatinSpanish': 'Spanish'}      # the game has it as a language of its own
MCM = {'transmog': 'truetransmog/src', 'combattext': 'hidecombattext/mod', 'cleanscreen': 'cleanscreen/mod'}
PUT = {'transmog': 'truetransmog/data/mcm', 'combattext': 'hidecombattext/loca', 'cleanscreen': 'cleanscreen/loca'}
MIND = V13 + '/fractured-vessel/mod/Localization/English/'

# the line at the top of an MCM page, otherwise it takes the English one from meta.lsx
ABOUT = {'compendium': 'New creatures for the wilds of Faerûn.', 'transmog': 'Transmog that keeps the real item. Only the look changes, your gear keeps its stats, name and rarity.',
    'combattext': 'Pick which popup text shows: damage numbers, misses, conditions, XP, dice rolls and NPC chatter.', 'cleanscreen': 'Hide the whole HUD with one key.'}

def read(path): return open(path, encoding='utf-8').read() if os.path.exists(path) else ''
def save(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f: f.write(text)
def handle(key): return 'h' + str(uuid.uuid5(uuid.UUID('5d0c7c55-0b0e-4a42-9a5e-6a1f4a3b7c10'), key)).replace('-', 'g')
def blueprint(mod): return glob.glob(f'{V13}/{MCM[mod]}/Mods/*/MCM_blueprint.json')[0]

def labels(mod, page):
    """gives every label on an MCM page a handle, back come {key: English}"""
    found = {}
    def tag(at, field, name, *into):
        if at.get(field):
            key = name if isinstance(name, str) else '.'.join(name); found[f'{mod}/{key}'] = at[field]; return handle(f'{mod}/{key}')
    def both(at, key, name, words):
        got = {'NameHandle': tag(at, name, key), 'DescriptionHandle': tag(at, words, key + '.text')}; at['Handles'] = {**at.get('Handles', {}), **{k: v for k, v in got.items() if v}}
    page['Handles'] = {'DescriptionHandle': tag(ABOUT, mod, 'about')}
    for tab in page['Tabs']:
        both(tab, 'tab.' + tab['TabId'], 'TabName', 'TabDescription')
        for part in tab.get('Sections', []): both(part, 'part.' + part['SectionId'], 'SectionName', 'SectionDescription')
        for item in [*tab.get('Settings', []), *(s for part in tab.get('Sections', []) for s in part['Settings'])]:
            both(item, item['Id'], 'Name', 'Description'); more = item.get('Options') or {}
            if more.get('Choices'): item['Handles']['ChoicesHandles'] = [tag({'c': c}, 'c', f"{item['Id']}.choice{i}") for i, c in enumerate(more['Choices'])]
            if item['Type'] == 'event_button':
                button = {'LabelHandle': tag(more, 'Label', item['Id'] + '.label')} if more.get('Label') else {}
                ask = more.get('ConfirmDialog')
                if ask: button['ConfirmDialogHandles'] = {f'{k}Handle': tag(ask, k, f"{item['Id']}.ask{k}") for k in ('Title', 'Message', 'ConfirmText', 'CancelText') if ask.get(k)}
                if button: item['Handles']['EventButtonHandles'] = button
    return found

def mind():
    return {f'mind/{h}': html.unescape(t) for f in sorted(glob.glob(MIND + '*.xml')) for h, t in re.findall(r'contentuid="(\w+)"[^>]*>(.*?)</content>', read(f), re.S)}
def creatures():
    out = {}
    for f in sorted(glob.glob(V13 + '/*/src/text.txt')):
        name = os.path.basename(os.path.dirname(os.path.dirname(f)))
        if not re.search('_(next|body|draft)$', name): out.update({f'{name}/{k}': v for k, v in (l.split(' = ', 1) for l in read(f).splitlines() if ' = ' in l)})
    return out
def collect():
    out = {**creatures(), **mind()}
    for mod in MCM: out.update(labels(mod, json.loads(read(blueprint(mod)))))
    extra = HERE + '/compendium_page.json'       # build.py --try writes this one
    out.update(json.loads(read(extra) or '{}')); return out

def text_for(lang): return json.loads(read(f'{HERE}/{SAME.get(lang, lang)}.json') or '{}')
def marks(text): return sorted(re.findall(r'\[\d\]|<[^>]*>|%[-\d.]*[sd]|\n', text))
def numbers(text): return sorted(re.findall(r'\d+', re.sub(r'\[\d\]|<[^>]*>', '', text)))
def check(only=()):
    en, bad = json.loads(read(HERE + '/en.json')), 0
    for lang in only or LANGS:
        have = text_for(lang); missing = [k for k in en if not have.get(k, '').strip()]; extra = [k for k in have if k not in en]
        broken = [k for k in en if k in have and marks(en[k]) != marks(have[k])]; odd = [k for k in en if k in have and k not in broken and numbers(en[k]) != numbers(have[k])]
        order = [k for k in en if k in have and re.findall(r'%[-\d.]*[sd]', en[k]) != re.findall(r'%[-\d.]*[sd]', have[k])]      # Lua fills them in one after the other
        same = [k for k in en if have.get(k) == en[k] and len(en[k].split()) > 3]; dash = [k for k in have if '—' in have[k] and '—' not in en.get(k, '')]
        bad += bool(missing or extra or broken or same or order)
        print(f'{lang}: {len(have)} of {len(en)}, missing {len(missing)} {missing[:4]}, unknown {len(extra)} {extra[:3]}, marks differ {len(broken)} {broken[:6]}, %d or %s in another order {order[:4]}, still English {len(same)} {same[:4]} | look at: numbers {len(odd)} {odd[:8]}, long dashes {len(dash)} {dash[:3]}')
    return bad

def loca(texts): return '<?xml version="1.0" encoding="utf-8"?>\n<contentList>\n' + ''.join(f'  <content contentuid="{h}" version="1">{html.escape(t, quote=False)}</content>\n' for h, t in texts.items()) + '</contentList>\n'
def write():
    for mod, root in MCM.items():
        path = blueprint(mod); page = json.loads(read(path)); found = labels(mod, page); save(path, json.dumps(page, indent=4, ensure_ascii=False) + '\n')
        for lang in ['English', *LANGS, *SAME]:
            words = found if lang == 'English' else text_for(lang)
            save(f'{V13}/{PUT[mod]}/{lang}.xml', loca({handle(k): words[k] for k in found if k in words}))
    for lang in [*LANGS, *SAME]:
        words = text_for(lang); save(f'{V13}/fractured-vessel/mod/Localization/{lang}/FracturedVessel.xml', loca({k[5:]: words[k] for k in mind() if k in words}))

def work():
    """every sentence once, for whoever translates: work.txt has `number | where it's from | English`, they write <Language>.txt with `number | translation`"""
    seen = {}
    for k, v in json.loads(read(HERE + '/en.json')).items(): seen.setdefault(v, []).append(k)
    return seen
def take(lang):
    lines, out = dict(re.findall(r'^(\d+) \| (.*)$', read(f'{HERE}/{lang}.txt'), re.M)), text_for(lang)
    for n, (en, keys) in enumerate(work().items(), 1):
        if str(n) in lines: out.update(dict.fromkeys(keys, lines[str(n)].strip().replace('\\n', '\n')))
    save(f'{HERE}/{lang}.json', json.dumps({k: out[k] for k in json.loads(read(HERE + '/en.json')) if k in out}, indent=0, ensure_ascii=False)); print(lang, len(lines), 'lines')

if __name__ == '__main__':
    if sys.argv[1] == 'collect': got = collect(); save(HERE + '/en.json', json.dumps(got, indent=0, ensure_ascii=False)); print(len(got), 'texts,', sum(len(v.split()) for v in got.values()), 'words')
    elif sys.argv[1] == 'check': sys.exit(bool(check(sys.argv[2:])))
    elif sys.argv[1] == 'work': save(HERE + '/work.txt', ''.join(f'{n} | {k[0]} | ' + en.replace('\n', '\\n') + '\n' for n, (en, k) in enumerate(work().items(), 1))); print(len(work()), 'lines')
    elif sys.argv[1] == 'take': [take(l) for l in sys.argv[2:]]
    elif sys.argv[1] == 'write': write()
