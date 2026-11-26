import numpy as np


def look_at(centre, target, roll):
    """Rotation of a camera at `centre` whose optical axis points to `target` (rows: its x, y, z axes)."""
    z = target - centre
    z /= np.linalg.norm(z)
    x = np.cross([0.0, 1.0, 0.0], z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    c, s = np.cos(roll), np.sin(roll)
    return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) @ np.array([x, y, z])


def intrinsics(rng, w, h, f):
    return np.array([[f, 0, w / 2 + rng.normal(0, w / 50)], [0, f * rng.uniform(0.97, 1.03), h / 2 + rng.normal(0, h / 50)], [0, 0, 1]])


def two_views(rng, n, size, noise, centre, depth=(4.0, 12.0), zoom=1.0, patch=None):
    """Matches of n scene points seen by camera 1 at the origin and camera 2 at `centre`, which
    looks back at the middle of the scene. `patch` = (x0, y0, side) keeps the points of image 1
    inside a small square; `zoom` is the focal length of camera 2 relative to camera 1."""
    w, h = size
    f = w * rng.uniform(0.8, 1.4)
    k1, k2 = intrinsics(rng, w, h, f), intrinsics(rng, w, h, f * zoom)
    x0, y0, side_x, side_y = (0, 0, w, h) if patch is None else (patch[0], patch[1], patch[2], patch[2])
    centre = np.asarray(centre, float)
    r = look_at(centre, np.array([0.0, 0.0, np.mean(depth)]) + rng.normal(0, 0.3, 3), rng.normal(0, 0.1))
    pts1, pts2 = [], []
    for _ in range(1000 * n):  # keep the points that both cameras see
        if len(pts1) == n:
            break
        uv = np.array([x0 + rng.uniform(0, side_x), y0 + rng.uniform(0, side_y), 1.0])
        world = rng.uniform(*depth) * np.linalg.solve(k1, uv)
        q = k2 @ r @ (world - centre)
        if q[2] > 0.5 and 0 <= q[0] / q[2] <= w and 0 <= q[1] / q[2] <= h:
            pts1.append(uv[:2])
            pts2.append(q[:2] / q[2])
    if len(pts1) < n:
        raise RuntimeError("camera 2 does not see the scene")
    pts1, pts2 = np.array(pts1), np.array(pts2)
    return {"pts1": pts1 + rng.normal(0, noise, pts1.shape), "pts2": pts2 + rng.normal(0, noise, pts2.shape)}


def rectified():
    """A rectified stereo pair: every point keeps its row and shifts left by its disparity."""
    pts1 = np.array([[2, 1], [6, 1], [9, 2], [4, 4], [8, 5], [1, 6], [5, 7], [9, 8]], float)
    disparity = np.array([1, 3, 2, 4, 1, 2, 3, 1], float)
    return {"pts1": pts1, "pts2": pts1 - np.c_[disparity, np.zeros(8)]}


def house():
    """The corners of a small house photographed from two sides, rounded to whole pixels."""
    corners = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)] + [[-1, -1.8, 0], [1, -1.8, 0]], float)
    k = np.array([[300, 0, 160], [0, 300, 120], [0, 0, 1]], float)
    out = []
    for c in ([-2.0, -1.0, -7.0], [3.0, -0.5, -6.0]):
        c = np.array(c)
        q = (corners - c) @ look_at(c, np.zeros(3), 0.0).T @ k.T
        out.append(np.round(q[:, :2] / q[:, 2:]))
    return {"pts1": out[0], "pts2": out[1]}


def tests():
    rng = np.random.default_rng(57)
    t = [rectified(), house()]
    for n, size, noise, centre, kw in [
        (8, (640, 480), 0.0, [2.0, 0.3, 0.5], {}),
        (8, (640, 480), 0.5, [-2.0, 0.5, -0.5], {}),
        (20, (4000, 3000), 0.0, [3.0, -1.0, 1.0], {}),
        (50, (640, 480), 0.5, [1.5, 0.2, 0.0], {}),
        (100, (1920, 1080), 1.0, [-2.5, 1.0, 1.0], {"zoom": 1.6}),  # two different cameras
        (150, (1280, 960), 0.5, [0.2, -0.1, 2.5], {}),  # moving forward: the epipole is inside the image
        (100, (4000, 3000), 0.3, [1.0, 0.2, 0.0], {"patch": (3300, 2400, 250)}),  # a small patch far from the origin
        (60, (4000, 3000), 0.5, [0.5, 0.0, 0.1], {"patch": (200, 2600, 300), "depth": (9.0, 11.0)}),  # a strip near the bottom edge, shallow scene, short baseline
        (200, (4000, 3000), 1.0, [-3.0, -1.5, 0.5], {}),
        (500, (1920, 1080), 2.0, [2.0, 1.0, -1.0], {"zoom": 0.7}),
    ]:
        t.append(two_views(rng, n, size, noise, centre, **kw))
    return t
