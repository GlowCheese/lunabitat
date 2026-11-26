import numpy as np

NOISE = 0.002  # sensor noise of each frame


class Scene:
    """A smooth synthetic picture given as a function of continuous (x, y): soft-edged rotated
    rectangles (straight edges, corners, flat insides) and patches of wavy texture on a flat
    background. Being a function, it can be sampled again after a sub-pixel motion."""

    def __init__(self, rng, h, w, n_rects, n_patches):
        self.h, self.w = h, w
        m = min(h, w)
        big = min(0.3 * m, 70.0)
        self.rects = [
            dict(cx=rng.uniform(0, w), cy=rng.uniform(0, h), a=rng.uniform(0.2, 1) * big, b=rng.uniform(0.2, 1) * big,
                 th=rng.uniform(0, np.pi), amp=rng.uniform(0.15, 0.4) * rng.choice([-1, 1]), s=rng.uniform(0.8, 1.5))
            for _ in range(n_rects)
        ]
        self.patches = [dict(cx=rng.uniform(0, w), cy=rng.uniform(0, h), rad=rng.uniform(0.5, 1.2) * big) for _ in range(n_patches)]
        ang, lam = rng.uniform(0, np.pi, 10), rng.uniform(7, 30, 10)
        self.waves = np.stack([2 * np.pi * np.cos(ang) / lam, 2 * np.pi * np.sin(ang) / lam, rng.uniform(0, 2 * np.pi, 10)], axis=1)

    def _near(self, cx, cy, reach):
        """The block of pixels within `reach` of (cx, cy): nothing else is touched by a shape there."""
        return (slice(max(0, int(cy - reach)), max(0, int(cy + reach) + 2)), slice(max(0, int(cx - reach)), max(0, int(cx + reach) + 2)))

    def __call__(self, x, y):
        """Sampled at the (H, W) arrays x, y, which are within a pixel of the pixel grid."""
        out = np.full(x.shape, 0.5)
        for q in self.rects:
            at = self._near(q["cx"], q["cy"], np.hypot(q["a"], q["b"]) + 40 * q["s"])
            c, s = np.cos(q["th"]), np.sin(q["th"])
            dx, dy = x[at] - q["cx"], y[at] - q["cy"]
            inside_a = (q["a"] - np.abs(c * dx + s * dy)) / q["s"]
            inside_b = (q["b"] - np.abs(c * dy - s * dx)) / q["s"]
            out[at] += q["amp"] / ((1 + np.exp(-inside_a)) * (1 + np.exp(-inside_b)))
        mask = np.zeros(x.shape)
        for q in self.patches:
            at = self._near(q["cx"], q["cy"], q["rad"] + 100)
            d = (q["rad"] - np.hypot(x[at] - q["cx"], y[at] - q["cy"])) / 2.5
            mask[at] = np.maximum(mask[at], 1 / (1 + np.exp(-d)))
        if self.patches:
            tex = sum(np.cos(kx * x + ky * y + ph) for kx, ky, ph in self.waves) / len(self.waves)
            out += 0.3 * mask * tex
        return out


def motion(rng, h, w, reach=0.8):
    """A small rotation and zoom about the centre plus a shift: no pixel moves more than `reach`."""
    half = np.hypot(h, w) / 2
    th = rng.uniform(-1, 1) * 0.3 * reach / half
    zoom = 1 + rng.uniform(-1, 1) * 0.3 * reach / half
    m = zoom * np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
    t = rng.uniform(-1, 1, 2) * 0.4 * reach / np.sqrt(2)
    return m, t


def frames(rng, scene, m, t):
    """frame1 = the scene; frame2 = the scene after every point p moved to c + m (p − c) + t."""
    h, w = scene.h, scene.w
    y, x = np.mgrid[0:h, 0:w].astype(float)
    c = np.array([(w - 1) / 2, (h - 1) / 2])
    inv = np.linalg.inv(m)
    dx, dy = x - c[0] - t[0], y - c[1] - t[1]
    f1 = scene(x, y)
    f2 = scene(c[0] + inv[0, 0] * dx + inv[0, 1] * dy, c[1] + inv[1, 0] * dx + inv[1, 1] * dy)
    f1 = np.clip(f1 + rng.normal(0, NOISE, f1.shape), 0, 1)
    f2 = np.clip(f2 + rng.normal(0, NOISE, f2.shape), 0, 1)
    return f1, f2


def true_flow(points, h, w, m, t):
    c = np.array([(w - 1) / 2, (h - 1) / 2])
    return (points - c) @ (m - np.eye(2)).T + t


def eigenvalues(frame1, r):
    """Both eigenvalues of the structure tensor at every pixel a point may sit on (else NaN)."""
    h, w = frame1.shape
    ix = (frame1[1:-1, 2:] - frame1[1:-1, :-2]) / 2
    iy = (frame1[2:, 1:-1] - frame1[:-2, 1:-1]) / 2
    k = 2 * r + 1

    def box(a):
        c = np.cumsum(np.pad(a, ((1, 0), (1, 0))), axis=0).cumsum(axis=1)
        return c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]

    sxx, sxy, syy = box(ix * ix), box(ix * iy), box(iy * iy)
    root = np.sqrt(((sxx - syy) / 2) ** 2 + sxy**2)
    lo, hi = np.full((h, w), np.nan), np.full((h, w), np.nan)
    lo[r + 1 : h - r - 1, r + 1 : w - r - 1] = (sxx + syy) / 2 - root
    hi[r + 1 : h - r - 1, r + 1 : w - r - 1] = (sxx + syy) / 2 + root
    return lo, hi


def pick_points(rng, frame1, r, min_eig, n):
    """n points: about a third on corners and texture (trustworthy), a third on edges (one large
    eigenvalue only), the rest anywhere. None sits so close to the threshold that rounding decides."""
    lo, hi = eigenvalues(frame1, r)
    safe = np.isfinite(lo) & (np.abs(lo - min_eig) > 0.02 * min_eig)
    groups = [safe & (lo >= min_eig), safe & (lo < min_eig) & (hi >= 4 * min_eig), safe]
    chosen = []
    for g, share in zip(groups, [n // 3, n // 3, n - 2 * (n // 3)]):
        ys, xs = np.nonzero(g)
        if len(ys) == 0:
            ys, xs = np.nonzero(safe)
        idx = rng.integers(0, len(ys), share)
        chosen.append(np.stack([xs[idx], ys[idx]], axis=1))
    points = np.concatenate(chosen)
    return points[rng.permutation(len(points))].astype(np.int64)


def random_test(rng, h, w, r, n, c_eig, n_rects, n_patches):
    scene = Scene(rng, h, w, n_rects, n_patches)
    m, t = motion(rng, h, w)
    f1, f2 = frames(rng, scene, m, t)
    min_eig = float(c_eig * (2 * r + 1) ** 2)
    points = pick_points(rng, f1, r, min_eig, n)
    return {"frame1": f1, "frame2": f2, "points": points, "r": r, "min_eig": min_eig, "_true": true_flow(points, h, w, m, t)}


def square_test():
    """One soft bright rectangle on a dark wall, moving as a whole: points on its four corners,
    on the middle of its four sides, inside it and outside it. The illustrative sample."""
    rng = np.random.default_rng(7)
    scene = Scene(rng, 64, 64, 0, 0)
    scene.rects = [dict(cx=29.0, cy=37.0, a=14.0, b=11.0, th=0.0, amp=0.4, s=1.0)]
    m, t = np.eye(2), np.array([0.5, -0.3])
    f1, f2 = frames(rng, scene, m, t)
    f1, f2 = f1 - 0.25, f2 - 0.25
    corners = [(15, 26), (43, 26), (15, 48), (43, 48)]
    sides = [(29, 26), (29, 48), (15, 37), (43, 37)]
    points = np.array(corners + sides + [(29, 37), (52, 12)], dtype=np.int64)
    return {"frame1": f1, "frame2": f2, "points": points, "r": 3, "min_eig": 0.02, "_true": true_flow(points, 64, 64, m, t)}


def tests():
    rng = np.random.default_rng(61)
    x, y = np.meshgrid(np.arange(7.0), np.arange(7.0))
    t = [
        # the statement's examples: x·y moves 0.5 px to the right; a ramp does the same
        {"frame1": x * y, "frame2": (x - 0.5) * y, "points": np.array([[3, 3], [2, 4]]), "r": 1, "min_eig": 1.0, "_true": np.array([[0.5, 0], [0.5, 0]])},
        {"frame1": 2 * x, "frame2": 2 * (x - 0.5), "points": np.array([[3, 3]]), "r": 1, "min_eig": 1.0, "_true": np.array([[0.5, 0]])},
        square_test(),
    ]
    # the smallest frames: one position only
    for r in (1, 10):
        s = 2 * r + 3
        f1 = rng.uniform(0, 1, (s, s))
        t.append({"frame1": f1, "frame2": np.clip(f1 + rng.normal(0, 0.02, (s, s)), 0, 1), "points": np.array([[r + 1, r + 1]] * 2), "r": r, "min_eig": 0.05, "_true": np.zeros((2, 2))})
    # nothing moves: the flow is exactly 0 everywhere
    f1 = rng.uniform(0, 1, (20, 30))
    pts = np.stack([rng.integers(3, 27, 40), rng.integers(3, 17, 40)], axis=1)
    t.append({"frame1": f1, "frame2": f1.copy(), "points": pts, "r": 2, "min_eig": 0.1, "_true": np.zeros((40, 2))})
    # a flat wall getting brighter: every sum is 0, and nothing can be measured
    t.append({"frame1": np.full((12, 9), 0.4), "frame2": np.full((12, 9), 0.6), "points": np.array([[4, 5], [3, 3], [5, 8]]), "r": 2, "min_eig": 1e-3, "_true": np.zeros((3, 2))})
    # a wide strip one window high
    strip = random_test(rng, 9, 200, 3, 60, 4e-4, 3, 2)
    t.append(strip)
    for (h, w), r, n, c_eig, n_rects, n_patches in [
        ((40, 56), 2, 60, 4e-4, 2, 1),
        ((120, 90), 4, 600, 3e-4, 4, 2),
        ((300, 400), 5, 6000, 5e-4, 12, 5),
        ((480, 640), 7, 20000, 3e-4, 30, 10),
        ((1024, 1024), 1, 400000, 6e-4, 100, 30),
        ((1024, 1024), 10, 400000, 4e-4, 100, 30),
    ]:
        t.append(random_test(rng, h, w, r, n, c_eig, n_rects, n_patches))
    return t
