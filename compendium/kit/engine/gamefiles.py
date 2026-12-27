"""puts a finished creature into the game's own formats: model, skeleton, moves, textures and the banks that tie them together"""
import os, re, shutil, subprocess, uuid, json, xml.etree.ElementTree as E, numpy as np
from xml.sax.saxutils import quoteattr
from PIL import Image
from scipy.spatial.transform import Rotation as R
import pack, dds, lod
Image.MAX_IMAGE_PIXELS = None

HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.dirname(HERE); COMPENDIUM = os.path.dirname(KIT)
GR2, DIVINE = KIT + '/gr2/bin/gr2.exe', os.environ.get('DIVINE', 'Divine.exe')
FAMILY = uuid.UUID('6d1f3f0e-2c0b-4c55-9d5e-0b8f6f2a7c41')
def uid(*what): return str(uuid.uuid5(FAMILY, '/'.join(what)))     # same words, same id, so saves keep working after a rebuild
# run from the creature's own folder: what comes out goes in its mod/, texts are looked up in its src/text.txt
WHO = os.path.basename(os.getcwd()); MOD, ROOT = f"CreatureCompendium_{uid('mod')}", os.getcwd().replace('\\', '/') + '/mod'; LARIAN = KIT + '/larian'

# lsx
KIND = dict(BoundsMax='fvec3', BoundsMin='fvec3', Center='fvec3', HairType='uint8', Initialized='bool', Localized='bool', MaterialType='uint8', Name='LSString', NeedsSkeletonRemap='bool', Radius='float', SourceFile='LSString', SupportsVertexColorMask='bool', LOD='uint8',
    SoundObjectActivationRange='float', SoundObjectIndex='uint8', ConstraintsPos='uint16', ConstraintsRot='uint16', Transform='mat4x4', ShowEquipmentVisuals='bool', ForcePresetValues='bool', PreviewVisualResourceID='guid', ShortNameSetId='guid', AnchorHand='uint8', Duration='float', IsPoseBank='bool', Looping='bool',
    Offset='float', SupportingLeg='uint8', TimeStep='float', Length='float', TextKeyType='uint8', Time='float', Track='uint8', Enabled='bool', ExportAsPreset='bool', IsColor='bool', Depth='int32', Height='int32', Width='int32', Type='int32', SRGB='bool', Streaming='bool',
    AdditiveLoopingBlendTime='float', AdditiveLoopingStart='float')
TEMPLATE = dict(**dict.fromkeys(('CanClimbLadders', 'CanFight', 'CanOpenDoors', 'SpotSneakers', 'InfluenceTreasureLevel', 'IsInspector'), 'bool'), Name='LSString', DisplayName='TranslatedString', Flag='int32', IsLootable='bool', LevelOverride='int32', Race='guid', Type='FixedString', Scale='float', GeneratePortrait='LSString')
BOUND = dict(Height='float', Max='fvec3', Min='fvec3', Radius='float', Shape='uint8', Type='uint8')
SKILL = dict(AIFlags='uint16', FallbackStartRound='int32', LearningStrategy='uint8', MinimumImpact='int32', OnlyCastOnSelf='bool', ScoreModifier='float', SpellCastingAbility='uint8', StartRound='int32')
class Node:
    def __init__(self, name, *kids, kinds=None, **values): self.name, self.kids, self.values, self.kinds = name, kids, values, kinds or {}
    def text(self, d):
        pad = '\t' * d; out = [f'{pad}<node id="{self.name}">']
        for k, v in self.values.items(): out.append(f'{pad}\t<attribute id="{k}" type="{self.kinds.get(k) or KIND.get(k, "FixedString")}" ' + (f'handle="{v[0]}" version="{v[1]}" />' if isinstance(v, tuple) else f'value={quoteattr(str(v), {chr(13): "&#xD;", chr(10): "&#xA;"})} />'))
        if self.kids: out += [f'{pad}\t<children>', *(k.text(d + 2) for k in self.kids), f'{pad}\t</children>']
        return '\n'.join(out + [f'{pad}</node>'])
def write(path, regions):
    """path inside the mod without its ending, regions: name -> nodes"""
    full = f'{ROOT}/{path}'; os.makedirs(os.path.dirname(full), exist_ok=True); body = ''.join(f'\t<region id="{r}">\n' + Node(r, *nodes).text(2) + '\n\t</region>\n' for r, nodes in regions.items())
    with open(full + '.lsx', 'w', encoding='utf-8') as f: f.write('<?xml version="1.0" encoding="utf-8"?>\n<save>\n\t<version major="4" minor="0" revision="9" build="0" lslib_meta="v1,bswap_guids" />\n' + body + '</save>\n')
def from_game(node):
    """one of the game's own entries, to change a little and use as ours"""
    return Node(node.get('id'), *[from_game(c) for c in node.findall('children/node')], kinds={a.get('id'): a.get('type') for a in node.findall('attribute')}, **{a.get('id'): (a.get('handle'), a.get('version')) if a.get('handle') else a.get('value') for a in node.findall('attribute')})
def entries(file, bank): return [n for r in E.parse(file).getroot().findall('region') if r.get('id') == bank for n in r.findall('node/children/node')]
def value(node, name): return next((a.get('value') for a in node.findall('attribute') if a.get('id') == name), None)

class Bones:
    """a skeleton of our own, with the extra points the game wants. points: name -> (bone it hangs on, where in mm in sculpt space)"""
    TO_SCULPT = np.array([[-1., 0, 0], [0, 0, -1], [0, 1, 0]])
    FLOOR = dict(Dummy_HitImpactFX=.5, Dummy_Custom_Anim=0, Dummy_FollowPhysics=0, Dummy_Playerlight=1, Dummy_OverheadFX=1)       # share of its height
    def __init__(self, names, parents, rest, height, points, tall=1, loose=False):
        """tall: mm in the world for one unit of the sculpt. loose: the points stay with their bone but don't get squashed with it"""
        floor = list(self.FLOOR); self.first = 1 + len(floor); names = [str(n) for n in names]; ix = names.index; self.TALL = tall
        self.names = ['Dummy_Root', *floor, *names, *points]; self.parents = [-1, *[0] * len(floor), *(self.first + p if p >= 0 else 0 for p in parents), *(0 if loose else self.first + ix(b) for b, _ in points.values())]
        still = np.tile(np.eye(4), (self.first, 1, 1)); still[1:, 2, 3] = [height / tall * h for h in self.FLOOR.values()]; self.still = still
        self.hang = []
        for b, at in points.values(): m = np.eye(4); m[:3, 3] = at; self.hang.append((ix(b), np.linalg.inv(rest[ix(b)]) @ m))
        w = self.whole(np.asarray(rest, float)); turn = np.eye(4); turn[:3, :3] = self.TO_SCULPT; self.rest = turn.T @ w @ turn; self.rest[:, :3, 3] /= 1000
    def whole(self, w):
        """our own bones, one frame or many, with the points added"""
        one = w.ndim == 3; w = w[None] if one else w; more = [w[:, b:b + 1] @ m for b, m in self.hang]
        for (b, m), at in zip(self.hang, more): at[..., :3, :3] = w[:, b:b + 1, :3, :3] / stretch(w[:, b:b + 1]) @ m[:3, :3]
        w = np.concatenate([np.repeat(self.still[None], len(w), 0), w, *more], 1); return w[0] if one else w
    @classmethod
    def of(cls, sk, height, points, tall=1):
        """a skeleton with bones that change size says in HANG what they hang on"""
        return cls(sk.names, getattr(sk, 'HANG', sk.parents), sk.REST, height, points, tall, hasattr(sk, 'HANG'))
    def weights(self, w): return np.pad(w, ((0, 0), (self.first, len(self.hang))))
def at_rest(sk):
    """how a skeleton stands in sculpt space, mm. The ones on the game's own bones only know it in the game's space"""
    if hasattr(sk, 'REST'): return np.asarray(sk.REST, float)
    turn = np.eye(4); turn[:3, :3] = sk.TO_SCULPT; w = turn @ np.asarray(sk.rest, float) @ turn.T; w[:, :3, 3] *= 1000; return w
class Hung:
    """a skeleton of the game's with some points of ours hung on it, the same kind as in Bones"""
    def __init__(self, sk, points):
        ix = sk.names.index; rest = at_rest(sk); self.names = [*sk.names, *points]; self.parents = [*sk.parents, *(ix(b) for b, _ in points.values())]; self.TO_SCULPT, self.TALL = sk.TO_SCULPT, getattr(sk, 'TALL', 1); self.more = len(points); self.hang = []
        for b, at in points.values(): m = np.eye(4); m[:3, 3] = at; self.hang.append((ix(b), np.linalg.inv(rest[ix(b)]) @ m))
        turn = np.eye(4); turn[:3, :3] = sk.TO_SCULPT; new = turn.T @ self.whole(rest)[len(sk.names):] @ turn; new[:, :3, 3] /= 1000; self.rest = np.concatenate([sk.rest, new])
    def whole(self, w): return np.concatenate([w, *(w[..., b:b + 1, :, :] @ m for b, m in self.hang)], -3)
    def weights(self, w): return np.pad(w, ((0, 0), (0, self.more)))
class Lamps:
    """eyes that go dark when the page says so. What glows lies 3 mm over the eyeball, on a bone of its own, and sinks into it. sheet: number of the eyes in mesh.npz.
    eyes = Lamps(sk), then Hung(sk, eyes.points) or **eyes.points in Bones, Lamp=dict(over='Eye', glow=...) last in dress(), and Clips(eyes.lit(anims, bones), {})"""
    def __init__(self, sk, sheet=2, deep=12, tall=1):
        deep = deep / tall; over = 3 / tall
        d = np.load('game/mesh.npz'); tri = d['tri_uv'][d['sheet'] == sheet]; bone = d['weights'][d['vert'][tri[:, 0]]].argmax(1); img = np.asarray(Image.open('game/eye_glow.jpg').convert('L').resize((1024, 1024)), float)
        mix = np.random.default_rng(3).dirichlet((1, 1, 1), 24); spots, uv = mix @ d['pos'][d['vert'][tri]], mix @ d['uv'][tri] % 1 * 1023; bright = img[uv[..., 1].astype(int), uv[..., 0].astype(int)]; face = mix @ d['nrm'][d['vert'][tri]]
        self.points, self.sink, rest = {}, {}, at_rest(sk); seen = np.zeros(bright.shape)
        for b in np.unique(bone):
            eye = sk.parents[b] if sk.parents[b] in bone else b; mine = bone == eye; way = (bright[mine][..., None] * face[mine]).sum((0, 1)); way /= np.linalg.norm(way)      # a pupil looks where its eye does
            self.points[f'Lamp_{sk.names[b]}'] = sk.names[b], rest[b][:3, 3]; self.sink[f'Lamp_{sk.names[b]}'] = -deep * way; seen[bone == b] = (over - deep * face[bone == b] @ way) * tall
        self.left = (bright * (seen > -1)).sum() / bright.sum(); assert self.left < .05, f'{self.left:.0%} of the glow still shows when the eyes are dark'
    def lit(self, a, bones, on=None):
        """the moves of anims.npz with these bones in them, how bright when is in page/about.js. on: move -> [from, to] in seconds for every eye, when it isn't"""
        out = {}
        if on is None: text = open('page/about.js', encoding='utf-8').read(); text = text[text.index('glows:'):]; text = text[:re.search(r'\n  },?\s', text).start()]
        for k in [k[:-2] for k in a if k.endswith('_t')]:
            t, w = a[k + '_t'], bones.whole(a[k + '_w']); keys = on is None and re.search(rf'\b{k}: \[(\[.*?\])\]', text)
            for (n, way), (start, end) in zip(self.sink.items(), on and (on.get(k) or [(9e9, 9e9)] * len(self.sink)) or ()):
                i = bones.names.index(n); dark = np.clip(np.maximum(start - t, t - end) / .1 + .5, 0, 1); w[:, i, :3, 3] += dark[:, None] * (w[:, i, :3, :3] @ way)
            if keys:
                keys = np.array(re.findall(r'\[([\d.]+), ([\d.]+)\]', keys[1]), float); off = np.clip((.4 - np.interp(t, *keys.T)) / .1, 0, 1)
                for n, way in self.sink.items(): i = bones.names.index(n); w[:, i, :3, 3] += off[:, None] * (w[:, i, :3, :3] @ way)
            out |= {k + '_t': t, k + '_w': w}
        return out
SOUNDS = dict(Dummy_R_HandFX=1, Dummy_L_HandFX=2, Dummy_BodyFX=3, Dummy_MouthFX=4)
NO_IK = 'f5fad62c-7b9b-fceb-8d42-69bc0b2319df'       # Larian's blueprint for bodies without legs, asks for no bones
FACES = dict(Socket_HeadFX='0 1 0 0\r\n0 0 -1 0\r\n-1 0 0 0\r\n0 0 0 1\r\n', Socket_CombatLookAt='1 0 0 0\r\n0 1 0 0\r\n0 0 1 0\r\n0 0 0 1\r\n'); FACES['Socket_CinematicLookAt'] = FACES['Socket_CombatLookAt']

# shorthand for the templates. LIKE: whose click shapes it borrows, by size. BASE: what kind of thing it hangs under
LIKE = dict(small='cfd89ae1-16dc-4bb9-b9cf-451fb224084d', man='62dea8a9-f623-4ca8-867a-cefe27f741ac', big='bab47bad-3278-43da-a9c5-83b8aec1b1da', giant='a28ef6b9-4dbb-4617-8345-37fe56101c29', hulk='bfe9ad10-c5f7-4a08-a2af-acefb296ffcc',
    low='ffb05cca-cf38-4586-981f-7dca89092ff5', beast='6cd57ec0-7f04-452c-8fb9-31cae384b916', long='0ea356fc-7a6f-4c60-8017-86349e2777ab', heap='4f694363-716d-48be-bb05-bfcf558a081f', eye='319efbbe-f9f3-4584-804e-3e17d47d1136')
BASE = dict(aberration='f0ee45be-07a3-4961-8600-5720e6e59510', floater='2751f474-424e-4693-85dc-cb5bebbba259', monstrosity='a0fd95e9-a8cc-4dc6-91bf-96c6f46014f0', walker='d8fe1694-b407-4024-b5e9-9c4c7cdeb880', humanoid='4538a3e9-9b44-4b85-bf38-ede763e868b2',
    giant='d4b4e732-b3c4-45ac-bc0c-3146bee19a60', undead='4bc22186-b2ea-4a03-a0f2-dc16b754bb91', construct='79d7d583-dead-45c0-9862-770fe5fb7d60', demon='1201799d-0e4e-4f6f-ab26-dbb87b7f7712', devil='c1e665be-edbf-4528-b8a2-235eca4e61fe')
TAG = dict(DEMON='9a187721-0588-4f3c-ba9c-bff4989001b9', DEVIL='6abb4b64-51a7-4d63-9359-66f0047a6fe2', FIEND='44be2f5b-f27e-4665-86f1-49c5bfac54ab', UNDEAD='33c625aa-6982-4c27-904f-e47029a9b140', GIANT='375bd683-249f-488e-8ada-4ea49df5540d', HUMANOID='7fbed0d4-cabc-4a9d-804e-12ca6088a0a8',
    MONSTROSITY='081a2ef4-dc1b-4d5b-bae3-8db81bef1d06', ABERRATION='f6fd70e6-73d3-4a12-a77e-f24f30b3b424', CONSTRUCT='22e5209c-eaeb-40dc-b6ef-a371794110c2', MONSTER='90101158-141e-4896-8e60-f8db03f6dde3', TROLL='df87ba10-f7bd-43f9-8af1-29dd378b3e29', CANTSPEAK='693d950b-2617-43ac-8e3c-2ff5fda7f956',
    NO_POCKETS='fe2e65d3-a8de-45bf-a372-c339adec669e', FLIES='801bd716-0666-4dd5-b449-45ffa9a52a0f', OVER_CHASMS='8803503b-64e0-49dd-ba5b-0c4f2c5cc0b5')
ARMED = dict(sword='f6fa9d34-e804-4dd2-819b-5fbc9bcd8364', dagger='8c360b6c-0d4b-48be-bc94-a6ac7c8b5a52', trident='3a08ada3-1499-4fcd-b714-53b1691a549c', spear='ac3f0da3-0af0-4637-8d5a-06ea063e0860', bow='f709f223-f46c-44ff-8212-87ca9a2aa5dd')
def speak(who):
    """all the voice lines of one of the game's creatures, whatever they're called there. No battle cry or shout of its own: the attack does"""
    _heard or sound('Ghoul_Pain'); find = lambda k: next((n for n in (f'{who}_{k}', f'{who}_Voice_{k}', f'{who}_Voice_Combat_{k}', f'{who}_Voice_Combat_{k}_01') if n in _heard), None); out = {k: find(k) for k in ('Attack', 'Pain', 'Death', 'Dodge', 'Initiative', 'Shout')}
    out['Attack'] = out['Attack'] or find('Antic'); out['Initiative'] = out['Initiative'] or out['Shout'] or out['Attack']; out['Shout'] = out['Shout'] or out['Initiative']; return {k: v for k, v in out.items() if v}

class Creature:
    def __init__(self, name, sk, vanilla):
        """sk: names, parents, rest (metres, in the game's own space), to_sculpt, or Bones. vanilla: ids of what's borrowed from the creature it stands on, or just the bone its face is on"""
        self.name, self.sk, self.van = name, sk, vanilla; self.dir = f'Generated/Public/{MOD}/{name.title()}'; self.banks = {}; self.spells = {}; self.work = os.getcwd() + '/game/work'
        os.makedirs(f'{ROOT}/{self.dir}', exist_ok=True); os.makedirs(self.work, exist_ok=True); m = np.eye(4); m[:3, :3] = sk.TO_SCULPT; self.turn = m
        self.id = lambda *w: uid(name, *w); self.rest = np.array(sk.rest); self.unit = getattr(sk, 'TALL', 1) / 1000; self.rest[:, :3, 3] *= self.unit * 1000      # some were made a bit smaller than they should be
    def add(self, bank, **k): kids = k.pop('kids', []); self.banks.setdefault(bank, []).append(Node('Resource', *kids, **k)); return k['ID']
    def game(self, world): w = self.turn.T @ world @ self.turn; w = w.copy(); w[..., :3, 3] *= self.unit; return w

    def rows(self, world):
        """world matrices to place, turn and size next to the parent"""
        up = np.array(self.sk.parents); m = np.where((up < 0)[:, None, None], world, np.linalg.inv(world[..., up, :, :]) @ world); size = stretch(m); turn = m[..., :3, :3] / size
        off = np.abs(turn.swapaxes(-1, -2) @ turn - np.eye(3)).max((-1, -2)); assert off.max() < .02, f'{self.sk.names[np.argwhere(off == off.max())[0][-1]]} hangs on a squashed bone and gets skewed'
        return np.concatenate([m[..., :3, 3], R.from_matrix(turn.reshape(-1, 3, 3)).as_quat().reshape(*m.shape[:-2], 4), size[..., 0, :]], -1)
    def skeleton(self):
        n = f'{self.name}_Base'; file = f'{self.dir}/{n}.GR2'; self.bones = dict(bones=self.sk.names, parents=np.array(self.sk.parents), rest=self.rows(self.rest)[:, :7]); pack.save(f'{self.work}/bones.pack', **self.bones); run(GR2, 'bones', f'{self.work}/bones.pack', f'{ROOT}/{file}')
        old = self.van.get('skeleton')
        if old is None:
            head = self.van['head']; high = self.rest[self.sk.names.index('Dummy_OverheadFX'), 1, 3]; socket = lambda k, bone, m: Node('Sockets', Name=k, Bone=bone, BoneConstraint='', ConstraintsPos=0, ConstraintsRot=0, Transform=m)
            kids = [Node('Bones', Node('MapValue', kinds=dict(SoundObjectIndex='uint8'), SoundObjectActivationRange=40, SoundObjectIndex=SOUNDS[b]) if b in SOUNDS else Node('MapValue', SoundObjectActivationRange=-1), MapKey=b) for b in self.sk.names] + [socket(k, head, m) for k, m in FACES.items()]
            kids += [socket(k, 'Dummy_Root', f'1 0 0 0\r\n0 1 0 {high * h:.3f}\r\n0 0 1 0\r\n0 0 0 1\r\n') for k, h in (('Socket_DIAG_Camera', .8), ('Socket_COMBAT_Camera', .7))]
            self.skel = self.add('SkeletonBank', ID=self.id('skeleton'), Name=n, SourceFile=file, Template=f'{file[:-4]}.{self.sk.names[0]}.0', ClothColliderResourceID='', DynamicPhysicsResourceID=NONE, IKRigResourceID=NONE, Localized=False,
                PreviewAnimationResource='', PreviewVisualResource=self.id('body'), RagdollResourceID=NONE, SoftbodyResourceID=NONE, SpringResourceID=NONE, kids=kids); return
        own = {value(b, 'MapKey'): b for b in old.findall('children/node') if b.get('id') == 'Bones'}; kids = [from_game(own[b]) if b in own else Node('Bones', Node('MapValue', SoundObjectActivationRange=-1), MapKey=b) for b in self.sk.names]
        for s in old.findall('children/node'):
            if s.get('id') == 'Sockets': s = from_game(s); at = s.values.get('Transform'); s.values |= dict(Transform=grown(at, self.van['size'])) if at else {}; kids.append(s)
        self.skel = self.add('SkeletonBank', ID=self.id('skeleton'), Name=n, SourceFile=file, Template=f'{file[:-4]}.{self.sk.names[0]}.0', ClothColliderResourceID='', DynamicPhysicsResourceID=NONE, IKRigResourceID=value(old, 'IKRigResourceID'), Localized=False,
            PreviewAnimationResource='', PreviewVisualResource=self.id('body'), RagdollResourceID=value(old, 'RagdollResourceID'), SoftbodyResourceID=NONE, SpringResourceID=NONE, kids=kids)

    def body(self, parts, levels, materials):
        """parts: name -> pos, nrm, uv, tri, weights in sculpt space. levels: (triangle lists per part, metres until the next one)"""
        file, out, objects = f'{self.dir}/{self.name}_Body_A.GR2', {}, []; flip = self.sk.TO_SCULPT.T; names = []
        for level, (lists, far) in enumerate(levels):
            for part, p in parts.items():
                tri = lists[part]; ids, tri = np.unique(tri, return_inverse=True); tri = tri.reshape(-1, 3); pos, nrm, uv = p['pos'][ids], p['nrm'][ids], p['uv'][ids]
                a, b = pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]]; ua, ub = uv[tri[:, 1]] - uv[tri[:, 0]], uv[tri[:, 2]] - uv[tri[:, 0]]; det = ua[:, 0] * ub[:, 1] - ub[:, 0] * ua[:, 1]; s = np.where(np.abs(det) > 1e-12, np.sign(det), 0)[:, None]
                along, down = (a * ub[:, 1:] - b * ua[:, 1:]) * s, (b * ua[:, :1] - a * ub[:, :1]) * s; sums = [np.zeros_like(pos), np.zeros_like(pos)]
                for q, v in zip(sums, (along, down)):
                    for c in range(3): np.add.at(q, tri[:, c], v)
                along, down = (unit(v - nrm * (v * nrm).sum(1, keepdims=True)) for v in sums); hand = np.sign((np.cross(nrm, along) * down).sum(1, keepdims=True)); down = np.cross(nrm, along) * np.where(hand == 0, 1, hand)
                w = p['weights'][ids]; top = np.argsort(-w, 1)[:, :4]; tw = np.take_along_axis(w, top, 1); tw /= tw.sum(1, keepdims=True); q = np.floor(tw * 255).astype(int); q[:, 0] += 255 - q.sum(1); top = np.where(q > 0, top, top[:, :1])
                used = np.unique(top); n = f'{self.name}_{part}_A_Mesh' + (f'_LOD{level}' if level else ''); names.append(n)
                # Larian keeps "up the texture" where LSLib says tangent and "along it" where it says binormal
                out.update({f'{n}.{k}': v for k, v in dict(pos=pos @ self.sk.TO_SCULPT * self.unit, nrm=nrm @ self.sk.TO_SCULPT, tan=-down @ self.sk.TO_SCULPT, bin=along @ self.sk.TO_SCULPT, uv=uv, tri=tri[:, ::-1].ravel(), joints=np.searchsorted(used, top).astype('u1'), weights=q.astype('u1'), used=used, lod=np.array([level, far or 0], float)).items()})
                objects.append(Node('Objects', LOD=level, MaterialID=materials[part], ObjectID=f'{self.name}_Body_A.{n}.{len(objects)}', Physics='', Slot=''))
        pack.save(f'{self.work}/body.pack', meshes=names, **self.bones, **out); run(GR2, 'body', f'{self.work}/body.pack', f'{ROOT}/{file}')
        everything = np.concatenate([p['pos'] for p in parts.values()]) @ self.sk.TO_SCULPT * self.unit; self.box = everything.min(0), everything.max(0)
        self.visual('body', f'{self.name}_Body_A', 'NakedBody', file=file, kids=objects)
    def visual(self, key, name, slot, file=None, skeleton='', blueprint='', sets=(), kids=()):
        lo, hi = self.box if file else (np.zeros(3), np.zeros(3)); say = lambda v: ' '.join(f'{x:.6g}' for x in v)
        self.add('VisualBank', ID=self.id(key), Name=name, AttachBone='', AttachmentSkeletonResource='', BlueprintInstanceResourceID=blueprint, BoundsMax=say(hi), BoundsMin=say(lo), Center=say((lo + hi) / 2), ClothColliderResourceID='', HairPresetResourceId='', HairType=0, Initialized=True, Localized=False, MaterialType=0,
            NeedsSkeletonRemap=False, Radius=f'{np.linalg.norm(hi - lo) / 2:.6g}', ScalpMaterialId='', SkeletonResource=skeleton, SkeletonSlot='', Slot=slot, SoftbodyResourceID='', **(dict(SourceFile=file) if file else {}), SupportsVertexColorMask=False, Template=f'{file[:-4]}.{self.sk.names[0]}.0' if file else 'EMPTY_VISUAL_TEMPLATE',
            kids=[*(Node('AnimationWaterfall', Object=s) for s in sets or ['']), Node('Base'), *kids])

    def texture(self, name, img, kind):
        """fast when the picture hasn't changed since last time"""
        file = f'{self.dir}/{self.name}_{name}.DDS'; w, h = dds.save(f'{ROOT}/{file}', img, kind) if img is not None else reversed(np.frombuffer(open(f'{ROOT}/{file}', 'rb').read(20)[12:], '<i4'))
        return self.add('TextureBank', ID=self.id('texture', name), Name=f'{self.name}_{name}', Depth=1, Height=int(h), Width=int(w), Localized=False, SRGB=kind in ('color', 'cut'), SourceFile=file, Streaming=True, Template=f'{self.name}_{name}', Type=1)
    def material(self, name, base, textures, **settings):
        """base is one of the game's materials (its lsx, for the list of settings), textures and settings by the names in there"""
        top = E.parse(base).getroot().find('region/node'); kids = []; say = lambda v: ' '.join(map(str, v)) if isinstance(v, (tuple, list)) else v
        for n in top.findall('children/node'):
            p = value(n, 'ParameterName'); kind = n.get('id')
            if kind not in ('ScalarParameters', 'Vector3Parameters', 'Texture2DParameters'): continue
            v = dict(ExportAsPreset=value(n, 'ExportAsPreset'), GroupName=value(n, 'GroupName') or '', ParameterName=p or ''); mine = p in textures or p in settings
            if kind == 'Texture2DParameters': kids.append(Node(kind, Enabled=mine, ID=textures.get(p) or value(n, 'ID'), **v))
            else: t = 'float' if kind[0] == 'S' else 'fvec3'; kids.append(Node(kind, kinds=dict(Value=t, BaseValue=t), Enabled=mine, BaseValue=value(n, 'BaseValue'), Value=say(settings.get(p, value(n, 'Value'))), **v, **({} if kind[0] == 'S' else dict(IsColor=value(n, 'IsColor') or True))))
        left = set(textures) | set(settings); left -= {k.values['ParameterName'] for k in kids}; assert not left, f'{base} has no {left}'
        return self.add('MaterialBank', ID=self.id('material', name), Name=f'{self.name}_{name}', DiffusionProfileUUID=value(top, 'DiffusionProfileUUID') or '', MaterialType=value(top, 'MaterialType'), SourceFile=f'Public/Shared/Assets/Materials/Characters/{os.path.basename(base)[4:-4]}.lsf', kids=kids)

    def skin(self, name, files=None, base='CHAR_BASE_SSS', metal=False, glow=None, fresh=True, size=None, cut=False, rough=.06, tint=None, share=None, **settings):
        """a material out of game/<files>_color.jpg, _normal.png and _orm.jpg, only packed again when those changed. size: smaller than what was painted.
        rough: for a sheet without an orm picture, eyes mostly. tint: red, green and blue times the color picture, when the viewer page does that too.
        share: the name of a skin made before, takes its pictures and only adds the glow"""
        files = files or name.lower(); flat = lambda *rgb: np.tile(np.array(rgb, 'u1'), (16, 16, 1)); maps = {}
        def physical(a): a = dds.half(a.astype(float)); return np.stack([a[..., 2] * metal, a[..., 1], a[..., 0]], 2)       # metal, rough, shade
        for key, short, kind, end, plain in (('basecolor', 'BM', 'cut' if cut else 'color', 'color.png' if cut else 'color.jpg', None), ('normalmap', 'NM', 'normal', 'normal.png', (128, 128, 255)), ('physicalmap', 'PM', 'data', 'orm.jpg', (0, round(rough * 255), 255)), ('Glowmap', 'GM', 'color', 'glow.jpg', None)):
            file = f'game/{files}_{end}'; label = f'{name}_A_{short}'; out = f'{ROOT}/{self.dir}/{self.name}_{label}.DDS'
            if key == 'Glowmap' and not glow: continue
            if share and key != 'Glowmap': maps[key] = self.maps[share][key]; continue
            if not os.path.exists(file): maps[key] = self.texture(label, flat(*plain), kind); continue
            img = None
            if fresh and (not os.path.exists(out) or os.path.getmtime(out) < max(os.path.getmtime(file), os.path.getmtime(dds.__file__))):
                img = Image.open(file).convert('RGBA' if kind == 'cut' else 'RGB'); img = np.asarray(img.resize((size, size), Image.LANCZOS) if size and img.width > size else img); img = physical(img) if key == 'physicalmap' else img
                if tint and key == 'basecolor': img = (img * np.array([*tint, 1][:img.shape[2]])).astype('u1')
            maps[key] = self.texture(label, img, kind)
        self.maps = getattr(self, 'maps', {}) | {name: maps}
        if glow: settings = dict(GlowColor=(1, 1, 1), GlowMultiplier=glow) | settings
        return self.material(f'{name}_A', f'{LARIAN}/mat_{base}.lsx', maps, **settings)
    def dress(self, do, **sheets):
        """mesh and skins at once, one keyword per sheet in their order: Body={}, Head={}, Eye=dict(glow=1.5), Fur=dict(cut=True). cut: strips of hair with holes in the picture.
        Lamp=dict(over='Eye', glow=1.6): the glow of the eyes as a layer of its own, for Lamps"""
        base = lambda k: 'CHAR_BASE_AlphaTest_2S' if k.get('cut') else 'CHAR_BASE_GM' if k.get('glow') else 'CHAR_BASE_SSS'
        names = list(sheets); over = {i: names.index(k.pop('over')) for i, k in enumerate(sheets.values()) if 'over' in k}
        for i, of in over.items(): sheets[names[i]] |= dict(share=names[of], files=names[of].lower())
        self.mesh({i: (n, self.skin(n, fresh='textures' in do, **dict(base=base(k)) | k)) for i, (n, k) in enumerate(sheets.items())}, again='model' in do, over=over)
    def mesh(self, look, d=None, far=(14, 30), sizes=(22000, 8000), again=True, over=None):
        """the whole body in three weights out of game/mesh.npz. look: sheet number -> name and material. over: sheet -> the one it's a copy of, 3 mm above it and on its Lamp_ bones"""
        d = np.load('game/mesh.npz') if d is None else d; vert, tri = d['vert'], d['tri_uv']; sheet = np.zeros(len(vert), int); on = d['sheet'] if 'sheet' in d else np.zeros(len(tri), int); w = d['weights']; w = self.sk.weights(w) if hasattr(self.sk, 'weights') else w
        for s in look: sheet[tri[on == s]] = s
        assert (sheet[tri] == on[:, None]).all()
        if again or not os.path.exists('game/lod.npz'): np.savez('game/lod.npz', **dict(zip(('mid', 'far'), lod.reduce(d['pos'], tri, vert, w, sizes))))
        small = np.load('game/lod.npz'); self.whole = dict(pos=d['pos'][vert], nrm=d['nrm'][vert], uv=d['uv'], weights=w[vert]); lists = [tri, small['mid'], small['far']]
        for s, of in (over or {}).items():
            ids = np.flatnonzero(sheet == of); new = np.zeros(len(sheet), int); new[ids] = len(sheet) + np.arange(len(ids)); lists = [np.concatenate([t, new[t[sheet[t[:, 0]] == of]]]) for t in lists]; hung = self.whole['weights'][ids]
            for i, n in enumerate(self.sk.names):
                if n.startswith('Lamp_'): b = self.sk.names.index(n[5:]); hung[:, i], hung[:, b] = hung[:, b].copy(), 0
            extra = dict(pos=self.whole['pos'][ids] + .003 / self.unit * self.whole['nrm'][ids], nrm=self.whole['nrm'][ids], uv=self.whole['uv'][ids], weights=hung); self.whole = {k: np.concatenate([v, extra[k]]) for k, v in self.whole.items()}; sheet = np.r_[sheet, np.full(len(ids), s)]
        self.sheet = sheet
        self.body({n: self.whole for n, _ in look.values()}, [({n: t[sheet[t[:, 0]] == s] for s, (n, _) in look.items()}, away) for t, away in zip(lists, (*far, None))], dict(look.values()))

    def moves(self, clips, slots, fix=None, armed=()):
        """clips: name -> (times, world matrices in sculpt space, events). slots: clip -> which of the game's move slots play it.
        armed: ids of the move lists the body it stands on switches to with a weapon in hand, ours go in there too"""
        out = {}; full = {}
        for k, (t, world, events) in clips.items():
            w = self.game(world)
            if fix: w = fix(w)
            n = f'{self.name}_{k}'; out[n + '.t'] = np.asarray(t, float) - t[0]; rows = self.rows(w); out[n + '.at'] = rows[..., :7]; full[k] = n; out |= {n + '.size': rows[..., 7:]} if np.abs(rows[..., 7:] - 1).max() > 2e-3 else {}; file = f'{self.dir}/Moves/{n}.GR2'
            self.add('AnimationBank', ID=self.id('move', k), Name=n, AdditiveLoopingAnimationID='', AdditiveLoopingBlendTime=0, AdditiveLoopingStart=0, AnchorHand=0, Duration=f'{t[-1] - t[0]:.6g}', IsPoseBank=False, LeftTransitionAnimation='', Looping=any(e == 'loop' for e in events), Offset=0, PreviewVisualResource=self.id('body'), RightTransitionAnimation='',
                SkeletonResource=self.skel, SourceFile=file, SupportingLeg=0, Template=f'{file[:-4]}.Anim.0', TimeStep=1 / 30, kids=[happens(*e) for e in events if e != 'loop'])
        pack.save(f'{self.work}/moves.pack', clips=list(full.values()), skeleton=self.skel, bones=self.bones['bones'], **out); os.makedirs(f'{ROOT}/{self.dir}/Moves', exist_ok=True); run(GR2, 'moves', f'{self.work}/moves.pack', f'{ROOT}/{self.dir}/Moves')
        keys = {}
        for k, where in slots.items():
            for key in where: assert key not in keys, key; keys[key] = self.id('move', k)
        kids = Node('AnimationSet', Node('AnimationBank', Node('AnimationSubSets', *(Node('Object', Node('Animation', *(Node('Object', ID=v, MapKey=k) for k, v in keys.items())), FallBackSubSet='', MapKey=m) for m in ('', *armed))), ShortNameSetId=NONE))
        self.set = self.add('AnimationSetBank', ID=self.id('moves'), Name=f'{self.name}_Base', PreviewVisualResourceID=NONE, kids=[kids])
    def character(self, name='Body_A', size=None):
        self.visual('base', f'{self.name}_Base', 'Unassigned', skeleton=self.skel, blueprint=self.van.get('blueprint', NO_IK), sets=[self.set, *self.van.get('sets', [])])
        return self.add('CharacterVisualBank', ID=self.id('looks', name), Name=f'{self.name}_{name}', BaseVisual=self.id('base'), BodySetVisual=self.id('body'), Localized=False, ShowEquipmentVisuals=False,
            kids=[Node('MaterialOverrides', Node('ColorPreset', ForcePresetValues=False, GroupName='', MaterialPresetResource=''), Node('MaterialPresets'), MaterialResource=''), Node('RealMaterialOverrides')])
    def follow(self, cast='Jaw_M'):
        """for moves() on the game's own skeletons: its hand and foot points stay on ours, spells start at cast, and the rest of its helpers hold still"""
        ix = self.sk.names.index; rest = self.rest; still = [i for i, up in enumerate(self.sk.parents) if up == 0 and self.sk.names[i] != 'Root_M']; held = {}
        for k, b in (('Foot', 'Ankle'), ('Hand', 'Wrist')):
            for s in 'LR':
                if f'Dummy_{s}_{k}_IK' in self.sk.names: b_, i = ix(f'{b}_{s}'), ix(f'Dummy_{s}_{k}_IK'); r = np.linalg.inv(rest[b_]) @ rest[i]; r[:3, 3] = 0; held[i] = b_, r
        def fix(w):
            w = w.copy(); w[:, still] = rest[still]
            for i, (b, r) in held.items(): w[:, i] = w[:, b] @ r
            w[:, ix('Dummy_CastFX'), :3, 3] = w[:, ix(cast), :3, 3]; w[:, 0] = np.eye(4); return w
        return fix
    def tall(self):
        """how high it stands in its idle, metres"""
        w = np.load('game/anims.npz')['idle_w'][0]; w = self.sk.whole(w) if hasattr(self.sk, 'whole') else w; m = (self.game(w) @ np.linalg.inv(self.rest))[:, 1]
        p = self.whole['pos'] @ self.sk.TO_SCULPT * self.unit; y = (self.whole['weights'] @ m * np.c_[p, np.ones(len(p))]).sum(1); return round(float(np.percentile(y, 99.5)), 2)
    def being(self, like, base, race, level, spells, tags, voice, name='', title=None, also=(), height=None, **more):
        """template() with everything named the way we do. like, base and tags in the words above, spells: dict(Target='Bite Claw', Shout='Roar'), also: ones that aren't ours, voice: a creature of the game's or a dict"""
        who = self.name.title(); full = f'Compendium_{who}' + (f'_{name}' if name else ''); self.look = getattr(self, 'look', None) or self.character()
        like = E.fromstring(json.load(open(LARIAN + '/characters.json', encoding='utf8'))[LIKE[like]][2]); print('spawn', full, height := height or self.tall(), 'm')
        return self.template(full, like, **dict(parent=BASE[base], look=self.look, stats=full, race=race, title=title or self.name.lower(), level=level, height=height, archetype=f'compendium_{self.name.lower()}', loot=[f'Compendium_{who}'], CanClimbLadders=False,
            spells=[*(f'{k}_Compendium_{who}_{m}' for k, v in spells.items() for m in v.split()), *also], tags=[TAG[t] for t in tags.split()], voice=speak(voice) if isinstance(voice, str) else voice) | more)
    def talks(self, *names):
        """every say_ line in src/text.txt, for the templates with these names ('' is the plain one)"""
        who = self.name.title(); barks(who, [r.split(' = ')[0] for r in open('src/text.txt', encoding='utf-8') if r.startswith('say_')], [self.id('template', f'Compendium_{who}' + (f'_{n}' if n else '')) for n in names or ['']])
    def template(self, name, like, parent, look, stats, race, title, spells=(), statuses=(), tags=(), level=-1, stroll=1.4, run=7., height=2., radius=.5, archetype='base', loot=(), portrait='game/portrait.png', voice={}, **more):
        """what gets put in the world. like: the game's template it borrows its voice and click shapes from. title: a key in src/text.txt.
        race: what it says under its name, by the game's word for it: Aberration, Beast, Construct, Demon, Devil, Fiend, Giant, Humanoid, Monstrosity, Ooze, Plant, Undead... (larian/races.json)
        voice: other sounds than like's, Attack, Pain, Death, Dodge, Initiative, Idle1... -> a name from vanilla.py sounds"""
        borrowed = {a.get('id'): a.get('value') for a in like.findall('attribute') if a.get('id').startswith('Vocal') or a.get('id') in ('PhysicsTemplate', 'LadderLoopSpeed')} | {f'Vocal{k}ResourceID': sound(n) for k, n in voice.items()}; own = {k.get('id'): k for k in like.findall('children/node')}
        bounds = Node('Bounds', *(Node('Bound', Height=height, Max=f'{r * 1.6:.3f} {height} {r:.3f}', Min=f'{-r * 1.6:.3f} 0 {-r:.3f}', Radius=round(r, 3), Shape=2, Type=t, kinds=BOUND) for t, r in ((1, radius * .6), (2, radius), (0, radius / 2))))
        kids = [bounds, Node('LocomotionParams', kinds=dict.fromkeys(('MaxDashDistance', 'MovementSpeedDash', 'MovementSpeedSprint', 'MovementSpeedRun', 'MovementSpeedStroll', 'MovementSpeedWalk'), 'float'), MaxDashDistance=2.33, MovementSpeedDash=run, MovementSpeedSprint=run, MovementSpeedRun=run, MovementSpeedStroll=stroll, MovementSpeedWalk=stroll), from_game(own['PickingPhysics']),
            *carries(spells, statuses, tags, loot)]
        icon = f'Compendium_{self.name.title()}'; face = f'{ROOT}/Mods/{MOD}/GUI/Assets/Portraits/{icon}.DDS'; os.makedirs(os.path.dirname(face), exist_ok=True); dds.save(face, np.asarray(Image.open(portrait).convert('RGB')), 'color')      # from kit/portrait.py
        key = self.id('template', name); node = Node('GameObjects', *kids, kinds={**TEMPLATE, 'LadderLoopSpeed': 'float'}, **{**borrowed, **more}, AnubisConfigName='DefaultMonster', Archetype=archetype, CharacterVisualResourceID=look, DisplayName=(f'@{title}', 1), Flag=0, Icon=icon, IsLootable=True, LevelName='', LevelOverride=level, MapKey=key, Name=name, ParentTemplateId=parent, Race=race if len(race) == 36 else json.load(open(LARIAN + '/races.json', encoding='utf8'))[race], Stats=stats, Type='character')
        write(f'Public/{MOD}/RootTemplates/{key}', dict(Templates=[node])); return key
    def spell(self, c, name, lunge=False):
        """cut into <name>_Antic, <name> and <name>_Recover, stats.txt asks for it with "@moves:<name>". lunge: runs up to them first, for claws and teeth"""
        slot = lambda k: self.id('slot', k) if k in c.clips else ''
        for k in ('Prepare', 'Ready', 'Cancel', 'Lunge', name + '_Antic', name, name + '_Recover'):
            if k in c.clips and slot(k) not in c.slots[k]: c.slots[k].append(slot(k))
        self.spells[name] = ';'.join(f'{slot(k)},,' for k in ('Prepare', name + '_Antic', name, name + '_Recover', 'Ready', lunge and 'Lunge', 'Cancel', '', ''))
    def pose(self, c, *names):
        """a clip for a status to hold or play, "@moves:<name>" in stats.txt"""
        for k in names: self.spells[k] = self.id('slot', k); c.slots[k].append(self.spells[k])
    def save(self):
        with open(ROOT + '/moves.json', 'w') as f: json.dump(self.spells, f, indent=1)
        write(f'Public/{MOD}/Content/Assets/Characters/{self.name.title()}/[PAK]_{self.name}/_merged', self.banks); shutil.rmtree(self.work, ignore_errors=True)

class Clips:
    """cuts our moves into what the game wants to play and says where they go. where: move name -> slots, from larian/<creature>/slots.json.
    parents: for bones that get squashed, or what hangs on them comes out skewed halfway between two poses"""
    def __init__(self, a, where, whole=None, parents=None):
        self.parents = parents; self.a, self.clips, self.slots, self.whole = a, {}, {}, whole or (lambda w: w); self.where = {re.sub('^.*?_DFLT_', '', k): v for k, v in where.items()}
    def pose(self, src, at=0): return self.whole(self.a[src + '_w'][at]) if isinstance(src, str) else src[1][at]
    def get(self, src): return (self.a[src + '_t'], self.whole(self.a[src + '_w'])) if isinstance(src, str) else src
    def cut(self, src, start=0., end=1e9): t, w = self.get(src); i = (t >= start - 1e-4) & (t <= end + 1e-4); return t[i] - t[i][0], w[i]
    def still(self, src, at=0.): t, w = self.get(src); x = w[np.abs(t - at).argmin()]; return np.array([0, 1.]), np.stack([x, x])
    def after(self, pose, src, start=0., long=.35):
        """src from start on, but coming out of another pose first. What was at second t is now at long + t - start"""
        t, w = self.get(src); i = t >= start - 1e-4; t, w = t[i] - t[i][0], w[i]; t0, w0 = self.ease(pose, w[0], long); return np.r_[t0[:-1], t0[-1] + t], np.concatenate([w0[:-1], w])
    def grounded(self, src, feet):
        """a move that hangs in the air, let down until a foot is as low as it is in idle"""
        t, w = self.get(src); feet = list(feet); w = w.copy(); w[:, :, 2, 3] -= np.maximum(w[:, feet, 2, 3].min(1) - self.pose('idle')[feet, 2, 3].min(), 0)[:, None]; return t, w
    def add(self, name, src, start=0., end=None, *events, keys=()):
        """src: a move, or times and poses. events: (what, second in the whole move) or loop. keys: the game's names for where it plays"""
        t, w = self.get(src); i = (t >= start - 1e-4) & (t <= (t[-1] if end is None else end) + 1e-4)
        self.clips[name] = t[i], w[i], [e if e == 'loop' else (e[0], e[1] - start, *e[2:]) for e in events]; self.slots[name] = [k for n in keys for k in self.where.get(n, [n])]
    def ease(self, x, y, long): t = np.arange(round(long * 30) + 1) / 30; s = t / t[-1]; return t, between(x, y, s * s * (3 - 2 * s), self.parents)
    def steps(self, src, bones, low=8):
        """when each foot comes down"""
        t, w = self.get(src); out = []
        for side, b in zip('LR', bones): z = w[:, b, 2, 3]; down = z < z.min() + low; out += [(f'Footstep_{side}', t[i]) for i in range(1, len(t)) if down[i] and not down[i - 1]]
        return out
    def usual(self, alone=(), names={}, sounds={}, feet=None):
        """everything but the attacks, out of moves with the usual names. alone: what it does when nobody's around. names: usual name -> the move that stands in for it. sounds: clip -> events, times count from the start of the clip.
        feet: the two foot bones, for footsteps. What it doesn't have (hidden, hide, unhide, spawn, dead) is made out of what it does. Sneak, sleep and asleep are found on their own"""
        have = lambda k: k in names or k + '_t' in self.a; names = {**names}; names |= {} if have('hidden') else dict(hidden='sneak' if have('sneak') else 'ready'); names |= {} if have('spawn') else dict(spawn='arrive' if have('arrive') else 'wake')
        up, low = self.pose(names.get('idle', 'idle')), self.pose(names.get('hidden', 'hidden')); names |= {k: self.ease(x, y, .5) for k, x, y in (('hide', up, low), ('unhide', low, up)) if not have(k)}
        sounds = {k: [(f'Vocal_{v}', at)] for k, v, at in (('Dodge', 'Dodge', .05), ('Hit', 'Pain', .04), ('Hit_Back', 'Pain', .04), ('Die', 'Death', .08), ('Initiative', 'Initiative', .15))} | sounds
        if feet: sounds |= {k: [*sounds.get(k, ()), *self.steps(names.get(k.lower(), k.lower()), feet)] for k in ('Walk', 'Run')}
        now = lambda k: names.get(k, k); loops = ('idle', 'ready', 'walk', 'run', 'dazed', 'hidden'); easy = {}
        lying = self.pose(now('dead')) if now('dead') + '_t' in self.a else self.pose(now('die'), -1); limp = now('dead') if now('dead') + '_t' in self.a else (np.array([0, 1.]), np.stack([lying, lying]))
        for k in (*loops, 'dodge', 'hit', 'hit_back', 'hide', 'unhide', 'spawn', 'die', 'dead', *alone): n = k.title(); self.add(n, limp if k == 'dead' else now(k), 0, None, *(['loop'] if k in loops else []), *(sounds.get(n, ()) if k != 'ready' else ()))
        self.add('Growl', now('ready'), 0, None, *sounds.get('Ready', ()))      # now and then in a fight, the loop itself stays quiet
        stand, ready, sway, walk, run = (self.pose(now(k)) for k in ('idle', 'ready', 'dazed', 'walk', 'run')); down = lying
        easy = dict(Prepare=(stand, ready, .4), Cancel=(ready, stand, .4), Walk_Start=(stand, walk, .25), Walk_End=(walk, stand, .3), Run_Start=(stand, run, .25), Run_End=(run, stand, .3), Dazed_Start=(stand, sway, .5), Dazed_End=(sway, stand, .5), Get_Up=(down, stand, 1.2))
        for n, (x, y, long) in easy.items(): self.add(n, self.ease(x, y, long), 0, None, *sounds.get(n, ()))
        self.add('Lunge', now('run'), 0, .33)
        self.add('Go', now('ready'), 0, .5, ('React', .2), ('Cast', .35))      # flying off somewhere starts with a cast too
        self.add('Initiative', now('initiative') if 'initiative' in names else now('ready'), 0, None, *sounds.get('Initiative', ()))
        self.alone = [(f'IDLE_Random_Peace_0{i + 1}', k.title()) for i, k in enumerate(alone)] + [('IDLE_Random_Peace', alone[0].title())] if alone else []
        if have('sneak'): self.add('Sneak', now('sneak'), 0, None, 'loop', *sounds.get('Sneak', ())); self.alone.append(('LOCO.*Sneak', 'Sneak'))
        if have('sleep') and have('asleep'):
            self.add('Sleep', now('sleep'), 0, None, *sounds.get('Sleep', ())); self.add('Asleep', now('asleep'), 0, None, 'loop'); self.add('Wake', now('wake'), 0, None, *sounds.get('Wake', ()))
            self.alone += [('STAT_Sleep.*Start', 'Sleep'), ('STAT_Sleep.*Loop', 'Asleep'), ('STAT_Sleep.*End', 'Wake')]
    def attack(self, name, src, start, end, *events):
        """cut where the wind-up ends and where the blow is over. events: in seconds of the whole move"""
        src = self.get(src); last = src[0][-1]
        for n, lo, hi in ((name + '_Antic', 0, start), (name, start, end), (name + '_Recover', end, last)): self.add(n, src, lo, hi, *(e for e in events if lo <= e[1] < hi or n.endswith('Recover') and e[1] == hi))
    def blow(self, name, src, *hits, more=(), shout=None, start=None, end=None):
        """attack() with the cuts worked out from when it hits, in seconds of the whole move. more: extra events. shout: when it yells, 0 for not at all"""
        src = self.get(src); start = max(.08, hits[0] - .16) if start is None else start; end = min(hits[-1] + .3, src[0][-1] - .1) if end is None else end; shout = max(.02, start - .2) if shout is None else shout
        self.attack(name, src, start, end, *([('Vocal_Attack', shout)] if shout else []), *more, ('React', max(start, hits[0] - .06)), *((f'Cast{i + 1 if i else ""}', t) for i, t in enumerate(hits)))
    def wings(self, off, lift, up, down):
        """rules for fill() out of three moves: leaving the ground at lift seconds into off, staying up, coming down"""
        self.add('Takeoff', off, 0, lift, ('React', lift - .15), ('Cast', lift - .05)); self.add('Rise', off, lift); self.add('Fly', up, 0, None, 'loop'); self.add('Land', down, 0, None)
        return [('Skill_(Fly|JumpFlight).*Cast', 'Takeoff'), ('Skill_(Fly|JumpFlight).*(TakeOff|Ascend)', 'Rise'), ('Skill_(Fly|JumpFlight).*(Landing|Recover|Descend)|LOCO_(Fall|Thrown).*(End|Land)', 'Land'), ('Skill_(Fly|JumpFlight).*Loop|LOCO_(Fall|Thrown).*Loop|LOCO_Climb', 'Fly')]
    def fill(self, rules=(), main=None):
        """for a skeleton of our own: every slot the game's creatures have gets one of our moves, or it falls back to nothing and stands there with its arms out. main: the attack it uses when the game just wants it to hit something"""
        rules = [*rules, *getattr(self, 'alone', []), ('^IDLE_Random_Combat', 'Growl'), ('Skill_(Fly|JumpFlight).*Cast', 'Go')] + ([('^CMBT.*Antic', main + '_Antic'), ('^CMBT.*(Attack|Cast)', main), ('^CMBT.*Recover', main + '_Recover')] if main else [])
        taken = {k for v in self.slots.values() for k in v}; names = {}
        for c in ('Spectator', 'Ghoul', 'Imp'):
            for by in json.load(open(f'{LARIAN}/{c}/slots.json')).values():
                for n, keys in by.items():
                    for k in keys: names.setdefault(k, re.sub('^.*?_(DFLT|1HS|XB)_', '', n))
        for k, n in names.items():
            if k in taken: continue
            for look, clip in [*rules, *FILL]:
                if re.search(look, n):
                    if clip: self.slots[clip].append(k)
                    break
# the first one that fits
FILL = [('EMOT|Additive|TPose|^PM_|^CC_|^TRAV|^CUST|Pitch|Yaw|^\\?', None), ('^IDLE.*Combat', 'Ready'), ('^IDLE', 'Idle'), ('DeathPose|Deathpose', 'Dead'), ('^DIE', 'Die'),
    ('LOCO_(Run|Sprint).*Start', 'Run_Start'), ('LOCO_(Run|Sprint).*End', 'Run_End'), ('LOCO_(Run|Sprint)', 'Run'), ('LOCO_(Walk|Stroll|Sneak|Passive).*Start', 'Walk_Start'), ('LOCO_(Walk|Stroll|Sneak|Passive).*End', 'Walk_End'), ('LOCO_(Walk|Stroll|Sneak|Passive)', 'Walk'),
    ('Dodge', 'Dodge'), ('REAC.*_B_', 'Hit_Back'), ('REAC', 'Hit'), ('STAT_(KO|Sleep).*Start', 'Die'), ('STAT_(KO|Sleep).*Loop', 'Dead'), ('STAT_(KO|Sleep).*End', 'Get_Up'), ('STAT_Sneak.*Start', 'Hide'), ('STAT_Sneak.*Loop', 'Hidden'), ('STAT_Sneak.*End', 'Unhide'),
    ('STAT.*Start', 'Dazed_Start'), ('STAT.*End', 'Dazed_End'), ('STAT', 'Dazed'), ('Spawn', 'Spawn'), ('Initiative|Victory', 'Initiative'), ('Prepare', 'Prepare'), ('Cancel', 'Cancel'), ('Loop|Fall|Fly|Climb|Jump', 'Ready'), ('Recover|Landing|End', 'Cancel')]

NONE = '00000000-0000-0000-0000-000000000000'
_heard = {}
def sound(name):
    if not _heard: _heard.update(json.load(open(LARIAN + '/sounds.json')))
    if name not in _heard: raise SystemExit(f'no sound {name}, look with vanilla.py sounds')
    if _heard[name][2].startswith('cinematic'): raise SystemExit(f'{name} is from {_heard[name][2]}, only loaded for its scene')
    return _heard[name][0]
def carries(spells=(), statuses=(), tags=(), loot=()):
    skill = lambda s: Node('Skill', AIFlags=0, FallbackStartRound=-1, LearningStrategy=0, MinimumImpact=0, OnlyCastOnSelf=False, ScoreModifier=1, Skill=s, SpellCastingAbility=0, StartRound=0, kinds=SKILL)
    return [Node('SkillList', *map(skill, spells)), Node('StatusList', *(Node('Status', Object=x) for x in statuses)), Node('Tags', *(Node('Tag', Object=x, kinds=dict(Object='guid')) for x in tags)), Node('Treasures', *(Node('TreasureItem', Object=x) for x in loot))]
def animal(name, parent, stats, level, title=None, spells=(), statuses=(), tags=(), loot=('Empty',), stroll=None, run=None, **more):
    """one of the game's own creatures with our stats, name and level. parent: its template, everything else comes from there, the name too if title is left out, the speed too without stroll and run"""
    pace = {f'MovementSpeed{k}': run if k in ('Dash', 'Sprint', 'Run') else stroll for k in ('Dash', 'Sprint', 'Run', 'Stroll', 'Walk')}; steps = [Node('LocomotionParams', kinds=dict.fromkeys(pace, 'float'), **pace)] if run else []
    key = uid(WHO.upper(), 'template', name); node = Node('GameObjects', *carries(spells, statuses, tags, loot), *steps, kinds={**TEMPLATE, 'LadderLoopSpeed': 'float'}, **more, **(dict(DisplayName=(f'@{title}', 1)) if title else {}), LevelName='', LevelOverride=level, MapKey=key, Name=name, ParentTemplateId=parent, Stats=stats, Type='character')
    write(f'Public/{MOD}/RootTemplates/{key}', dict(Templates=[node])); return key
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-12)
def stretch(m): return np.linalg.norm(m[..., :3, :3], axis=-2, keepdims=True)       # how long each axis of a bone is
EFFECT = dict(Enabled='bool', EffectResourceGuid='guid', UUID='guid', StartTextKey='LSString', EndTextKey='LSString', Value='LSString', MaxDistance='float', MinDistance='float', **dict.fromkeys(('DetachSource', 'DetachTarget', 'KeepRotation', 'KeepScale', 'MainHand', 'OffHand', 'UseDistance', 'UseOrientDirection', 'UseScaleOverride'), 'bool'))
def effect(name, *parts):
    """the game's effects on a bone of ours, from one moment of a move to another. parts: (effect id, bone, start, end), the last two can be left out"""
    kids = []
    for i, (what, bone, *when) in enumerate(parts):
        keys = dict(zip(('StartTextKey', 'EndTextKey'), when)); off = dict.fromkeys(('DetachSource', 'DetachTarget', 'KeepRotation', 'MainHand', 'OffHand', 'UseDistance', 'UseOrientDirection', 'UseScaleOverride'), False)
        kids.append(Node('EffectInfo', Node('TargetBone', kinds=EFFECT, Value=bone), kinds=EFFECT, BindSourceTo='SourceEntity', BindTargetTo='TargetEntity', EffectResourceGuid=what, Enabled=True, KeepScale=True, MaxDistance=0, MinDistance=0, Pivot='Target', UUID=uid('effect', name, str(i)), **off, **keys))
    key = uid('effect', name); full = f'{ROOT}/Public/{MOD}/MultiEffectInfos/{key}.lsx'; os.makedirs(os.path.dirname(full), exist_ok=True)
    node = Node('MultiEffectInfos', *kids, kinds=dict(Name='LSString', UUID='guid'), Name=name, UUID=key)
    with open(full, 'w', encoding='utf-8') as f: f.write(HEAD % ('0', '9', '0', 'bswap_guids') + '\t<region id="MultiEffectInfos">\n' + node.text(2) + '\n\t</region>\n</save>\n')
    return key
HEAD = '<?xml version="1.0" encoding="utf-8"?>\n<save>\n\t<version major="4" minor="%s" revision="%s" build="%s" lslib_meta="v1,%s" />\n'
BARK = dict(automated='bool', category='LSString', MapKey='int32', MapValue='int32', list='LSString', SpeakerMappingId='guid', endnode='bool', Root='bool', speaker='int32', HasTagRule='bool', TagText='TranslatedString', LineId='guid', stub='bool', TagCombineOp='uint8')
def barks(who, keys, speakers):
    """a line over somebody's head, one small dialogue each. keys are in src/text.txt, Lua plays them with Osi.QRY_StartDialog_Fixed("@key", guid). StartVoiceBark refuses them"""
    bank = []; N = lambda name, *kids, **v: Node(name, *kids, kinds=BARK, **v)
    for k in keys:
        me = uid('bark', WHO, k); path = f'Mods/{MOD}/Story/%s/{who}/{k}'
        said = N('TaggedText', N('TagTexts', N('TagText', TagText=(f'@{k}', 1), LineId=uid('line', WHO, k), stub=True)), N('RuleGroup', N('Rules'), TagCombineOp=0), HasTagRule=True)
        line = N('node', N('children'), N('GameData', N('AiPersonalities'), N('MusicInstrumentSounds'), N('OriginSound')), N('Tags'), N('setflags'), N('checkflags'), N('TaggedTexts', said), constructor='TagGreeting', UUID=uid('node', WHO, k), endnode=True, Root=True, speaker=0)
        talk = N('dialog', N('DefaultAddressedSpeakers', N('Object', MapKey=0, MapValue=-1)), N('speakerlist', N('speaker', index='0', list=';'.join(speakers), SpeakerMappingId=uid('speaker', WHO, k))), N('nodes', line, N('RootNodes', RootNodes=uid('node', WHO, k))), automated=True, category='Voice bark', UUID=me)
        full = f"{ROOT}/{path % 'DialogsBinary'}.lsx"; os.makedirs(os.path.dirname(full), exist_ok=True)
        text = talk.text(2).replace('<node id="node">', '<node id="node" key="UUID">').replace('<node id="speaker">', '<node id="speaker" key="index">').replace('<node id="Object">', '<node id="Object" key="MapKey">').replace('id="AiPersonalities"', 'id="AiPersonalities" key="AiPersonality"')
        with open(full, 'w', encoding='utf-8') as f: f.write(HEAD % ('6', '0', '1', 'bswap_guids,lsf_keys_adjacency') + '\t<region id="dialog">\n' + text + '\n\t</region>\n</save>\n')
        no = dict.fromkeys(('AllowDeadSpeakers', 'BlockFTB', 'EnableTimeline', 'IsAllowingJoinCombat', 'isBehaviour', 'isPrivateDialog', 'isSubbedDialog', 'isWorld'), False)
        bank.append(Node('Resource', Node('SpeakerSlotsWithLines', kinds=dict(HasLines='bool'), HasLines=True), kinds={**dict.fromkeys(no, 'bool'), 'automated': 'bool'}, ID=me, Name=f'Compendium_{who}_{k}', SourceFile=path % 'Dialogs' + '.lsj', automated=True, **no))
    write(f'Public/{MOD}/Content/Assets/Dialogs/[PAK]_{who}/_merged', dict(DialogBank=bank))
def grown(text, by): m = np.array(text.split(), float).reshape(4, 4); m[:3, 3] *= by; return ''.join(' '.join(f'{x:.4f}' for x in r) + '\r\n' for r in m)      # LSLib only takes it like this
def run(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode or 'FATAL' in r.stdout: raise SystemExit(f'{os.path.basename(cmd[0])} {cmd[1:3]}: {(r.stdout + r.stderr)[-1500:]}')
    return r.stdout
VOICE = dict(Attack=1, Death=2, Dodge=3, Pain=4, Shout=7, Spawn=8, Alert=9, Angry=10, Awake=11, Victory=13, Relaxed=15, Exhausted=17, Initiative=19, Weak=20, Recover=22, Idle1=24, Idle2=25, Idle3=26, IdleCombat1=27, IdleCombat2=28, IdleCombat3=29)
SPOTS = dict(right=1, left=2, body=3, mouth=4)
def happens(what, t, long=.1, track=0):
    """what goes off in a move: Cast when a hit lands, React just before it, Footstep_L, Vocal_Attack, or a name an effect waits for.
    One of the game's sounds: "body:Bulette_Foley_Turn", also right, left (hands) or mouth in front, that's where it comes from"""
    if ':' in what: where, name = what.split(':'); return Node('Events', Node('Properties', kinds=dict(SoundObjectIndex='uint8'), Resource=sound(name), SoundObjectIndex=SPOTS[where]), ID=name, Length=long, Time=f'{t:.6g}', Track=5, TextKeyType=1)
    v = dict(ID=what, Length=long, Time=f'{t:.6g}', Track=track)
    if what.startswith(('Footstep', 'Scuff')): return Node('Events', Node('Properties', kinds=dict(FootID='uint8', PlayHearingFX='bool', PlayScuff='bool', PlaySlideFX='bool', PlaySound='bool', PlayStepFX='bool', Slide='bool'), FootID=int(what.endswith('R')), PlayHearingFX=True, PlayScuff=what[0] == 'S', PlaySlideFX=False, PlaySound=what[0] == 'F', PlayStepFX=True, Slide=False), TextKeyType=3, **v)
    if what.startswith('Vocal'): return Node('Events', Node('Properties', kinds=dict(EVocalType='uint8', SoundObjectIndex='uint8'), EVocalType=VOICE[what[6:]], SoundObjectIndex=4), TextKeyType=13, **v)
    return Node('Events', Node('Properties'), TextKeyType=8 if what.startswith('Cast') and what != 'CastSlash' else 15 if what == 'React' else 0, **v)

def between(a, b, at, parents=None):
    """world matrices on the way from pose a to pose b"""
    if parents is not None:
        a, b = (np.stack([np.linalg.inv(w[p]) @ m if p >= 0 else m for p, m in zip(parents, w)]) for w in (a, b)); out = between(a, b, at)
        for i, p in enumerate(parents):
            if p >= 0: out[:, i] = out[:, p] @ out[:, i]
        return out
    out = np.repeat(a[None], len(at), 0); s = np.asarray(at)[:, None]; big, then = stretch(a), stretch(b)
    for i in range(len(a)): q = R.from_matrix(a[i, :3, :3] / big[i]); out[:, i, :3, :3] = (q * R.from_rotvec((q.inv() * R.from_matrix(b[i, :3, :3] / then[i])).as_rotvec() * s)).as_matrix() * (big[i] * (1 - s[:, None]) + then[i] * s[:, None]); out[:, i, :3, 3] = a[i, :3, 3] * (1 - s) + b[i, :3, 3] * s
    return out
