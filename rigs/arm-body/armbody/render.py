"""A small numpy rasteriser: same perspective camera for shaded, depth and normal pictures."""
import numpy as np
from PIL import Image

LIGHT = np.array([-0.45, 0.55, 0.70])
LIGHT /= np.linalg.norm(LIGHT)


# ---- prop meshes: each returns (verts, faces) ------------------------------------------------------------
def tube(path, radius, sides=14, closed=False, cap=True):
    path = np.asarray(path, float)
    n = len(path)
    radius = np.broadcast_to(np.asarray(radius, float), n)
    V, F = [], []
    prev = None
    for i in range(n):
        d = path[(i + 1) % n] - path[i - 1] if closed else path[min(i + 1, n - 1)] - path[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        if prev is None:
            prev = np.cross(d, [0, 0, 1.0] if abs(d[2]) < 0.9 else [1.0, 0, 0])
        u = prev - d * np.dot(prev, d)
        u /= np.linalg.norm(u)
        prev = u
        w = np.cross(d, u)
        a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
        V.append(path[i] + radius[i] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    V = np.vstack(V)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            c, e = j * sides + k, j * sides + (k + 1) % sides
            F += [(a, b, c), (b, e, c)]
    if cap and not closed:
        base = len(V)
        V = np.vstack([V, path[0], path[-1]])
        for k in range(sides):
            F.append((base, (k + 1) % sides, k))
            F.append((base + 1, (n - 1) * sides + k, (n - 1) * sides + (k + 1) % sides))
    return V, np.array(F)


def ellipsoid(c, axes, r, n=14):
    """axes: 3x3 columns, r: three radii"""
    th = np.linspace(0, np.pi, n)
    ph = np.linspace(0, 2 * np.pi, n * 2, endpoint=False)
    V = np.array([[np.sin(t) * np.cos(p), np.sin(t) * np.sin(p), np.cos(t)] for t in th for p in ph])
    V = (V * r) @ np.asarray(axes).T + c
    m = len(ph)
    F = []
    for i in range(n - 1):
        for k in range(m):
            a, b = i * m + k, i * m + (k + 1) % m
            F += [(a, a + m, b), (b, a + m, b + m)]
    return V, np.array(F)


def box(c, R, h):
    s = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
    V = (s * h) @ np.asarray(R).T + c
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    V2 = np.vstack([V[list(f)] for f in q])
    F = []
    for i in range(6):
        b = i * 4
        F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    return V2, np.array(F)


def vnormals(V, F):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, F[:, k], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def raster(objs, W, center, half, dist):
    """objs: list of (V, F, rgb). returns depth (cm from camera, inf=empty), normal, colour buffers"""
    zbuf = np.full(W * W, np.inf)
    nbuf = np.zeros((W * W, 3))
    cbuf = np.zeros((W * W, 3))
    for V, F, rgb in objs:
        if not len(F):
            continue
        rel = V - center
        depth = dist - rel[:, 2]
        s = (W / 2) / half * dist / depth
        P = np.stack([W / 2 + rel[:, 0] * s, W / 2 - rel[:, 1] * s], 1)
        N = vnormals(V, F)
        tri = P[F]
        lo = np.clip(np.floor(tri.min(1) - 0.5).astype(int), 0, W - 1)
        hi = np.clip(np.ceil(tri.max(1)).astype(int), 0, W - 1)
        on = (tri.max(1) >= 0).all(1) & (tri.min(1) < W).all(1)
        e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
        area = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
        ids = np.where(on & (np.abs(area) > 1e-9))[0]
        if not len(ids):
            continue
        w = (hi[ids, 0] - lo[ids, 0] + 1)
        cnt = w * (hi[ids, 1] - lo[ids, 1] + 1)
        t = np.repeat(ids, cnt)
        k = np.arange(cnt.sum()) - np.repeat(np.cumsum(cnt) - cnt, cnt)
        ww = np.repeat(w, cnt)
        px = lo[t, 0] + k % ww
        py = lo[t, 1] + k // ww
        dx, dy = px + 0.5 - tri[t, 0, 0], py + 0.5 - tri[t, 0, 1]
        b1 = (dx * e2[t, 1] - dy * e2[t, 0]) / area[t]
        b2 = (e1[t, 0] * dy - e1[t, 1] * dx) / area[t]
        b0 = 1 - b1 - b2
        ins = (b0 >= -1e-6) & (b1 >= -1e-6) & (b2 >= -1e-6)
        t, px, py = t[ins], px[ins], py[ins]
        B = np.stack([b0[ins], b1[ins], b2[ins]], 1)
        inv = B / depth[F[t]]
        z = 1 / inv.sum(1)
        pix = py * W + px
        order = np.lexsort((z, pix))
        first = order[np.unique(pix[order], return_index=True)[1]]
        first = first[z[first] < zbuf[pix[first]]]
        at = pix[first]
        zbuf[at] = z[first]
        pc = inv[first] * z[first][:, None]
        nn = np.einsum('ni,nij->nj', pc, N[F[t[first]]])
        nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        nn[nn[:, 2] < 0] *= -1
        nbuf[at] = nn
        cbuf[at] = rgb
    return zbuf.reshape(W, W), nbuf.reshape(W, W, 3), cbuf.reshape(W, W, 3)


def _lit(z, n, c, W):
    diff = np.clip(n @ LIGHT, 0, 1)
    shade = 0.36 + 0.68 * diff + 0.10 * np.clip(n[..., 2], 0, 1) ** 8
    img = c * shade[..., None]
    empty = ~np.isfinite(z)
    img[empty] = (226, 228, 232)
    # a thin dark line where one thing passes in front of another, so fingers read
    zz = np.where(empty, 1e4, z)
    edge = np.zeros_like(empty)
    for ax in (0, 1):
        for sh in (1, -1):
            edge |= (np.roll(zz, sh, ax) - zz) > 0.9
    img[edge & ~empty] *= 0.55
    return img


def shaded(objs, size, center, half, dist, glass=(), ss=2):
    W = size * ss
    z, n, c = raster(objs, W, center, half, dist)
    img = _lit(z, n, c, W)
    if glass:
        zg, ng, cg = raster(glass, W, center, half, dist)
        front = np.isfinite(zg) & (zg < z)
        lit = cg * (0.55 + 0.5 * np.clip(ng @ LIGHT, 0, 1))[..., None]
        rim = 1 - np.abs(ng[..., 2])
        a = np.clip(0.28 + 0.6 * rim ** 2, 0, 0.9)
        img[front] = (img * (1 - a[..., None]) + lit * a[..., None])[front]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)


def depth_normal(objs, size, center, half, dist):
    z, n, _ = raster(objs, size, center, half, dist)
    hit = np.isfinite(z)
    near, far = z[hit].min(), z[hit].max()
    d = np.zeros((size, size))
    d[hit] = 40 + 215 * (far - z[hit]) / max(far - near, 1e-6)
    nm = np.where(hit[..., None], n, np.array([0, 0, 1.0]))
    nm = nm * np.array([-1.0, 1, 1])          # asked for: red = facing picture LEFT, green = up, blue = camera
    return (Image.fromarray(d.astype(np.uint8), 'L'),
            Image.fromarray(np.clip((nm + 1) * 127.5, 0, 255).astype(np.uint8)), float(near), float(far))
