"""lighter versions of a mesh for when it's far away. Points only get merged into a neighbour, so what's left keeps its own uv, bones and normal"""
import numpy as np
from numba import njit

@njit(cache=True)
def _merge(P, tri, V, order, U, W, a1, a2, b1, b2, start, ring, most):
    n = len(P); busy = np.zeros(n, np.bool_); near = np.full(n, -1, np.int64); done = 0
    for e in order:
        if done >= most: break
        u, v = U[e], W[e]
        if busy[u] or busy[v]: continue
        shared = 0; good = True
        for k in range(start[v], start[v + 1]):
            t = ring[k]
            for c in range(3): near[V[t, c]] = v
        for k in range(start[u], start[u + 1]):
            t = ring[k]; q = V[t]
            if busy[q[0]] or busy[q[1]] or busy[q[2]]: good = False; break
            if q[0] == v or q[1] == v or q[2] == v: shared += 1; continue
            p = [P[q[0]], P[q[1]], P[q[2]]]; old = np.cross(p[1] - p[0], p[2] - p[0])
            for c in range(3):
                if q[c] == u: p[c] = P[v]
            new = np.cross(p[1] - p[0], p[2] - p[0]); lo, ln = np.sqrt((old * old).sum()), np.sqrt((new * new).sum())
            if ln < 1e-9 or (old * new).sum() < .35 * lo * ln: good = False; break
        if not good or shared != 2: continue
        both = 0; seen = [-1]
        for k in range(start[u], start[u + 1]):
            for c in range(3):
                x = V[ring[k], c]
                if x != u and x != v and near[x] == v and x not in seen: both += 1; seen.append(x)
        if both != 2: continue
        for k in range(start[u], start[u + 1]):
            t = ring[k]
            for c in range(3):
                busy[V[t, c]] = True
                if tri[t, c] == a1[e]: tri[t, c] = b1[e]
                elif tri[t, c] == a2[e]: tri[t, c] = b2[e]
        done += 1
    return done

def reduce(P, tri, vert, weights, goals):
    """P per point, tri in split points, vert from split point to point. One triangle list per goal, from many to few"""
    tri = tri.astype(np.int64).copy(); P = P.astype(float); n = len(P); size = np.linalg.norm(P.max(0) - P.min(0)); out = []
    F = P[vert[tri]]; N = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]); area = np.linalg.norm(N, axis=1, keepdims=True); N /= np.maximum(area, 1e-12); plane = np.c_[N, -(N * F[:, 0]).sum(1)]
    Q = np.zeros((n, 4, 4)); K = np.einsum('ti,tj->tij', plane, plane) * area[:, :, None]
    for c in range(3): np.add.at(Q, vert[tri[:, c]], K)
    tie = np.zeros(n); np.add.at(tie, vert[tri].ravel(), np.repeat(area[:, 0], 3)); H = np.c_[P, np.ones(n)]; W = weights.astype(np.float32)
    for goal in goals:
        while len(tri) > goal:
            V = vert[tri]; m = len(tri); a, b = tri[:, [0, 1, 2]].T.ravel(), tri[:, [1, 2, 0]].T.ravel(); va, vb = vert[a], vert[b]
            key = np.minimum(va, vb) * n + np.maximum(va, vb); o = np.argsort(key, kind='stable'); k = key[o]; first = np.flatnonzero(np.r_[True, k[1:] != k[:-1]]); count = np.diff(np.r_[first, len(k)]); two = first[count == 2]; i, j = o[two], o[two + 1]
            open_ = np.zeros(n, bool); rim = o[np.concatenate([first[count == 1], first[count > 2]])]; open_[va[rim]] = open_[vb[rim]] = True
            flip = va[i] != va[j]; ja, jb = np.where(flip, b[j], a[j]), np.where(flip, a[j], b[j])       # the same end of the edge in both triangles
            split = np.zeros(n, int); np.add.at(split, vert[np.unique(tri)], 1)
            U, X = np.r_[va[i], vb[i]], np.r_[vb[i], va[i]]; a1, a2, b1, b2 = np.r_[a[i], b[i]], np.r_[ja, jb], np.r_[b[i], a[i]], np.r_[jb, ja]
            ok = ~open_[U] & (split[U] == 1 + (a1 != a2)) & ~((a1 == a2) & (b1 != b2)); q = Q[U] + Q[X]
            cost = np.einsum('ei,eij,ej->e', H[X], q, H[X]) + tie[U] * (((P[U] - P[X]) ** 2).sum(1) * .004 + (np.abs(W[U] - W[X]).sum(1) * size * .002) ** 2); cost[~ok] = np.inf
            order = np.argsort(cost)[:ok.sum()]; ring = np.argsort(V.ravel(), kind='stable') // 3; start = np.r_[0, np.cumsum(np.bincount(V.ravel(), minlength=n))]
            before = V.copy(); done = _merge(P, tri, V, order[:max(200, len(order) // 3)], U, X, a1, a2, b1, b2, start, ring, max(1, min((m - goal) // 2, m // 12)))
            if not done: break
            now = vert[tri]; moved = before != now; pairs = np.unique(np.c_[before[moved], now[moved]], axis=0); np.add.at(Q, pairs[:, 1], Q[pairs[:, 0]]); np.add.at(tie, pairs[:, 1], tie[pairs[:, 0]])
            tri = tri[(now[:, 0] != now[:, 1]) & (now[:, 1] != now[:, 2]) & (now[:, 0] != now[:, 2])]
        out.append(tri.copy())
    return out
