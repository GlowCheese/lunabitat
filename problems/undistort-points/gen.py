import numpy as np


def distort(points, K, dist):
    """The forward model of the statement: ideal pixels to distorted pixels."""
    k1, k2, p1, p2, k3 = dist
    x = (points[:, 0] - K[0, 2]) / K[0, 0]
    y = (points[:, 1] - K[1, 2]) / K[1, 1]
    r2 = x * x + y * y
    radial = 1 + r2 * (k1 + r2 * (k2 + r2 * k3))
    xd = x * radial + 2 * p1 * x * y + p2 * (r2 + 2 * x * x)
    yd = y * radial + p1 * (r2 + 2 * y * y) + 2 * p2 * x * y
    return np.stack([K[0, 0] * xd + K[0, 2], K[1, 1] * yd + K[1, 2]], axis=1)


def stiffness(dist, r_max):
    """The smallest eigenvalue of the forward model's Jacobian (symmetric, in normalised
    coordinates) over the disc r <= r_max. Positive everywhere on a convex region means the
    model is one-to-one there: the guarantee of the statement."""
    k1, k2, p1, p2, k3 = dist
    r, a = np.meshgrid(np.linspace(0, r_max, 300), np.linspace(0, 2 * np.pi, 180))
    x, y = r * np.cos(a), r * np.sin(a)
    r2 = x * x + y * y
    radial = 1 + r2 * (k1 + r2 * (k2 + r2 * k3))
    slope = 2 * (k1 + r2 * (2 * k2 + r2 * 3 * k3))
    jxx = radial + x * x * slope + 2 * p1 * y + 6 * p2 * x
    jxy = x * y * slope + 2 * p1 * x + 2 * p2 * y
    jyy = radial + y * y * slope + 6 * p1 * y + 2 * p2 * x
    return float(((jxx + jyy) / 2 - np.hypot((jxx - jyy) / 2, jxy)).min())


def camera(w, h, f, centre, radial, tangential):
    """K and dist of a camera whose ideal image is w x h. `radial` gives k1 r², k2 r⁴ and k3 r⁶
    at the image corner farthest from the principal point, `tangential` gives p1 r and p2 r there,
    so the same numbers mean the same strength for any focal length."""
    fx, fy = f
    cx, cy = centre
    K = np.array([[fx, 0, cx], [0, fy, cy], [0, 0, 1]], float)
    corners = np.array([[0, 0], [w - 1, 0], [0, h - 1], [w - 1, h - 1]], float)
    r = np.hypot((corners[:, 0] - cx) / fx, (corners[:, 1] - cy) / fy).max()
    dist = np.array([radial[0] / r**2, radial[1] / r**4, tangential[0] / r, tangential[1] / r, radial[2] / r**6])
    return K, dist


def case(true, K, dist, grid=None):
    """A test from its true points; checks the statement's guarantee on the disc that holds them."""
    r = np.hypot((true[:, 0] - K[0, 2]) / K[0, 0], (true[:, 1] - K[1, 2]) / K[1, 1]).max()
    assert r <= 1.5 and stiffness(dist, r) >= 0.3, (r, stiffness(dist, r))
    t = {"points": distort(true, K, dist), "K": K, "dist": dist, "_true": true}
    if grid is not None:
        t["_grid"] = np.array(grid)  # rows, columns: lets visual.py join the points with lines
    return t


def grid_points(w, h, rows, cols):
    x, y = np.meshgrid(np.linspace(0, w - 1, cols), np.linspace(0, h - 1, rows))
    return np.stack([x.ravel(), y.ravel()], axis=1)


def tests():
    rng = np.random.default_rng(57)

    def scatter(n, w, h):
        return np.stack([rng.uniform(0, w - 1, n), rng.uniform(0, h - 1, n)], axis=1)

    t = []
    # the statement's example: k1 only, numbers that work out by hand
    K0 = np.array([[100, 0, 50], [0, 100, 40], [0, 0, 1]], float)
    t.append(case(np.array([[50, 40], [150, 40], [50, 90], [110, 120]], float), K0, np.array([-0.2, 0, 0, 0, 0])))
    # a perfect lens: nothing to undo
    K, dist = camera(640, 480, (500, 500), (320, 240), (0, 0, 0), (0, 0))
    t.append(case(scatter(5, 640, 480), K, dist))
    # one point, in the corner of a wide-angle image
    K, dist = camera(1280, 720, (610, 615), (652, 348), (-0.24, 0.035, -0.003), (0.004, -0.003))
    t.append(case(np.array([[0.0, 719.0]]), K, dist))
    # a 9 x 13 grid behind a strong barrel lens (the sample picture)
    K, dist = camera(640, 480, (420, 420), (330, 232), (-0.24, 0.035, -0.003), (0.004, -0.003))
    t.append(case(grid_points(640, 480, 9, 13), K, dist, grid=(9, 13)))
    # the same grid behind a pincushion lens
    K, dist = camera(640, 480, (700, 690), (311, 247), (0.22, 0.03, 0), (-0.002, 0.003))
    t.append(case(grid_points(640, 480, 9, 13), K, dist, grid=(9, 13)))
    # every coefficient far from the others: p1, p2 and k3 cannot be mixed up
    K, dist = camera(800, 600, (520, 540), (380, 310), (-0.08, -0.05, 0.06), (0.02, -0.012))
    t.append(case(scatter(50, 800, 600), K, dist))

    lenses = [
        # n, (w, h), radial terms at the corner, tangential terms at the corner
        (1000, (4000, 3000), (0.03, -0.01, 0.002), (0.001, 0.0005)),  # a phone: mild
        (20000, (1920, 1080), (0.25, 0.04, 0.0), (0.003, -0.004)),  # strong pincushion
        (30000, (1920, 1440), (-0.25, 0.04, -0.005), (0.005, -0.005)),  # an action camera: strong barrel
        (1000000, (1920, 1080), (-0.16, 0.02, 0.0), (-0.003, 0.002)),  # a wide angle, a million points
    ]
    for n, (w, h), radial, tangential in lenses:
        diag = np.hypot(w, h)
        f = diag / (2 * rng.uniform(0.9, 1.2))  # the corner sits at a normalised radius near this
        f = (f * rng.uniform(0.98, 1.02), f * rng.uniform(0.98, 1.02))
        centre = (w / 2 + rng.uniform(-0.03, 0.03) * w, h / 2 + rng.uniform(-0.03, 0.03) * h)
        K, dist = camera(w, h, f, centre, radial, tangential)
        t.append(case(scatter(n, w, h), K, dist))
    return t
