"""a body of the game's own with moves of ours: their bones from kit/vanilla.py moves, their look with our move set in front"""
import json, numpy as np, xml.etree.ElementTree as E
from scipy.spatial.transform import Rotation as R, Slerp
import gamefiles as g
TO_SCULPT = np.array([[-1., 0, 0], [0, 0, -1], [0, 1, 0]]); TURN = np.eye(4); TURN[:3, :3] = TO_SCULPT

class Bones:
    """names, parents and rest for gamefiles, everything else in sculpt space: mm, z up, +y forward, its left is -x"""
    TO_SCULPT = TO_SCULPT
    def __init__(self, path):
        d = json.load(open(path, encoding='utf-8-sig')); self.names = [b['name'] for b in d['bones']]; self.parents = [b['parent'] for b in d['bones']]; self.moves = d['moves']
        self.local = np.array([b['rest'][:7] for b in d['bones']], float); self.rest = self.world(self.local); self.REST = self.sculpt(self.rest); self.ix = self.names.index
    def world(self, v):
        """from place and turn next to the parent, one pose or many"""
        m = np.tile(np.eye(4), (*v.shape[:-1], 1, 1)); m[..., :3, 3] = v[..., :3]; m[..., :3, :3] = R.from_quat(v[..., 3:7].reshape(-1, 4)).as_matrix().reshape(*v.shape[:-1], 3, 3)
        for i, p in enumerate(self.parents):
            if p >= 0: m[..., i, :, :] = m[..., p, :, :] @ m[..., i, :, :]
        return m
    def sculpt(self, w): w = TURN @ w @ TURN.T; w[..., :3, 3] *= 1000; return w
    def theirs(self, move, fps=30):
        """one of the game's moves in sculpt space, to look at and to line ours up with"""
        m = self.moves[move]; t = np.arange(round(m['length'] * fps) + 1) / fps; v = np.repeat(self.local[None], len(t), 0)
        for i, n in enumerate(self.names):
            k = np.array(m['tracks'].get(n, []), float).reshape(-1, 8)
            if len(k) == 0: continue
            at = np.clip(t, k[0, 0], k[-1, 0]); v[:, i, :3] = np.stack([np.interp(at, k[:, 0], k[:, j]) for j in (1, 2, 3)], 1); v[:, i, 3:] = Slerp(k[:, 0], R.from_quat(k[:, 4:8]))(at).as_quat() if len(k) > 1 else k[0, 4:8]
        return t, self.sculpt(self.world(v))

def creature(name, sk, skeleton):
    """nothing of theirs gets copied, only the ids are used"""
    he = g.Creature(name, sk, {}); he.skel = skeleton; he.bones = dict(bones=sk.names, parents=np.array(sk.parents), rest=he.rows(he.rest)); return he
def looks(he, xml, key, sets, blueprint, skeleton, **more):
    """the game's own look for a creature, only it asks our moves first. xml: kit/larian/<who>/look.xml"""
    if not hasattr(he, 'box'): he.box = np.zeros(3), np.zeros(3); he.visual('base', f'{he.name}_Base', 'Unassigned', skeleton=skeleton, blueprint=blueprint, sets=[he.set, *sets])
    node = g.from_game(E.fromstring(xml)); node.values |= dict(ID=he.id('looks', key), Name=f'{he.name}_{key}', BaseVisual=he.id('base')) | more; node.values.pop('_OriginalFileVersion_', None); he.banks.setdefault('CharacterVisualBank', []).append(node); return node.values['ID']
