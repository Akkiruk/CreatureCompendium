"""textures the way the game stores them: DXT1 for color and the physical map, DXT5 with x in alpha and y in green for normals, and DXT5 for hair with holes in it"""
import struct, numpy as np
from numba import njit, prange

@njit(cache=True)
def _pack(c): return (int(min(max(c[0] * 31 / 255 + .5, 0), 31)) << 11) | (int(min(max(c[1] * 63 / 255 + .5, 0), 63)) << 5) | int(min(max(c[2] * 31 / 255 + .5, 0), 31))
@njit(cache=True)
def _open(v):
    r, g, b = v >> 11, (v >> 5) & 63, v & 31; return np.array([(r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2)], np.float64)
@njit(cache=True)
def _pick(px, v0, v1, idx):
    a, b = _open(v0), _open(v1); pal = (a, b, (2 * a + b) / 3, (a + 2 * b) / 3); total = 0.
    for i in range(16):
        best = 1e18
        for k in range(4):
            d = ((px[i] - pal[k]) ** 2).sum()
            if d < best: best = d; idx[i] = k
        total += best
    return total
@njit(cache=True)
def _color(px):
    mean = np.zeros(3); cov = np.zeros((3, 3))
    for i in range(16): mean += px[i] / 16
    for i in range(16):
        d = px[i] - mean
        for a in range(3):
            for b in range(3): cov[a, b] += d[a] * d[b]
    axis = np.array([.5, 1., .5])
    for _ in range(6):
        n = np.zeros(3)
        for a in range(3):
            for b in range(3): n[a] += cov[a, b] * axis[b]
        s = np.sqrt((n * n).sum())
        if s < 1e-9: break
        axis = n / s
    axis = axis / np.sqrt((axis * axis).sum()); lo, hi = 1e9, -1e9
    for i in range(16): t = ((px[i] - mean) * axis).sum(); lo = min(lo, t); hi = max(hi, t)
    v0, v1 = _pack(mean + axis * hi), _pack(mean + axis * lo); idx, keep = np.zeros(16, np.int64), np.zeros(16, np.int64); err = _pick(px, v0, v1, keep); share = np.array([1., 0., 2 / 3, 1 / 3]); idx[:] = keep
    for _ in range(3):
        aa = bb = ab = 0.; ax, bx = np.zeros(3), np.zeros(3)
        for i in range(16): w = share[idx[i]]; aa += w * w; bb += (1 - w) ** 2; ab += w * (1 - w); ax += w * px[i]; bx += (1 - w) * px[i]
        det = aa * bb - ab * ab
        if abs(det) < 1e-9: break
        n0, n1 = _pack((ax * bb - bx * ab) / det), _pack((bx * aa - ax * ab) / det); e = _pick(px, n0, n1, idx)
        if e >= err: break
        err, v0, v1 = e, n0, n1; keep[:] = idx
    if v0 == v1: keep[:] = 0
    elif v0 < v1:
        v0, v1 = v1, v0
        for i in range(16): keep[i] = (1, 0, 3, 2)[keep[i]]
    out = np.uint64(v0) | (np.uint64(v1) << np.uint64(16))
    for i in range(16): out |= np.uint64(keep[i]) << np.uint64(32 + 2 * i)
    return out
@njit(cache=True)
def _alpha(a):
    hi, lo = int(a.max()), int(a.min()); out = np.uint64(hi) | (np.uint64(lo) << np.uint64(8))
    if hi == lo: return out
    for i in range(16):
        k = int((hi - a[i]) * 7 / (hi - lo) + .5); k = 0 if k == 0 else 1 if k == 7 else k + 1; out |= np.uint64(k) << np.uint64(16 + 3 * i)
    return out
@njit(cache=True, parallel=True)
def _blocks(img, alpha):
    h, w = img.shape[0] // 4, img.shape[1] // 4; step = 2 if alpha else 1; out = np.zeros((h, w, step), np.uint64)
    for y in prange(h):
        px, a = np.zeros((16, 3)), np.zeros(16)
        for x in range(w):
            for i in range(16):
                p = img[y * 4 + i // 4, x * 4 + i % 4]; px[i, 0] = p[0]; px[i, 1] = p[1]; px[i, 2] = p[2]
                if alpha: a[i] = p[3]
            if alpha: out[y, x, 0] = _alpha(a)
            out[y, x, step - 1] = _color(px)
    return out

def half(a):
    a = a[:max(a.shape[0] & ~1, 1), :max(a.shape[1] & ~1, 1)]
    if min(a.shape[:2]) == 1: return a.reshape(-1, 2, a.shape[2]).mean(1).reshape(max(a.shape[0] // 2, 1), max(a.shape[1] // 2, 1), -1)
    return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
def save(path, img, kind):
    """kind is color, cut (color with alpha), normal or data. Normals come in as r right, g up, b out, the way our viewer has them"""
    hair = kind == 'cut'; a = img[..., :3].astype(np.float32); h, w = a.shape[:2]; deep = kind == 'normal'; body, levels = b'', 0; kind = 'color' if hair else kind
    if kind == 'color': a = np.where(a <= 10.31475, a / 12.92 / 255, ((a / 255 + .055) / 1.055) ** 2.4)
    if deep: a = a / 127.5 - 1
    if hair: holes = img[..., 3:].astype(np.float32); solid = (holes > 127).mean()
    while True:
        if kind == 'color': out = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055) * 255
        elif deep: n = a / np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-6); out = np.stack([np.zeros(n.shape[:2]), 127.5 - n[..., 1] * 127.5, np.full(n.shape[:2], 255.), 127.5 + n[..., 0] * 127.5], 2)
        else: out = a
        if hair:        # as much hair far away as up close, or it thins out
            edge = max(np.quantile(holes, 1 - solid), 1.) if 0 < solid < 1 else 127.; out = np.concatenate([out, holes * 127.5 / edge if levels else holes], 2)
        out = np.pad(out, ((0, -out.shape[0] % 4), (0, -out.shape[1] % 4), (0, 0)), mode='edge'); body += _blocks(np.clip(np.round(out), 0, 255).astype(np.float64), deep or hair).tobytes(); levels += 1
        if a.shape[0] == a.shape[1] == 1: break
        a = half(a)
        if hair: holes = half(holes)
    size = max(1, w // 4) * max(1, h // 4) * (16 if deep or hair else 8)
    head = struct.pack('<4s7I44x8I5I', b'DDS ', 124, 0xA1007, h, w, size, 0, levels, 32, 4, int.from_bytes(b'DXT5' if deep or hair else b'DXT1', 'little'), 0, 0, 0, 0, 0, 0x401008, 0, 0, 0, 0)
    with open(path, 'wb') as f: f.write(head + body)
    return w, h
