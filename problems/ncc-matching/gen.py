import numpy as np

import demo


def texture(rng, H, W):
    """Random 1/f texture in [0, 1]: smooth blobs with fine detail, like a natural surface."""
    f = np.hypot(np.fft.fftfreq(H)[:, None], np.fft.rfftfreq(W)[None, :])
    f[0, 0] = 1
    spec = np.fft.rfft2(rng.normal(size=(H, W))) / f**1.5
    spec[0, 0] = 0
    g = np.fft.irfft2(spec, (H, W))
    return (g - g.min()) / (g.max() - g.min())


def match(rng, H, W, h, w, gain, offset, noise=0.02, flat=()):
    """A template and a scene that holds it once, seen as gain * template + offset plus sensor
    noise, on a background of the template's own average brightness. `flat` lists constant
    patches (value, height, width), blown highlights or dead black, placed beside the object."""
    template = 0.2 + 0.6 * texture(rng, h, w)
    scene = 0.3 + 0.4 * texture(rng, H, W)
    y, x = rng.integers(0, H - h + 1), rng.integers(0, W - w + 1)
    scene[y : y + h, x : x + w] = gain * template + offset
    scene = np.clip(scene + rng.normal(0, noise, (H, W)), 0, 1)
    for value, fh, fw in flat:
        while True:
            fy, fx = rng.integers(0, H - fh + 1), rng.integers(0, W - fw + 1)
            if fy + fh <= y or y + h <= fy or fx + fw <= x or x + w <= fx:
                break
        scene[fy : fy + fh, fx : fx + fw] = value
    return {"image": scene, "template": template}


def tests():
    rng = np.random.default_rng(57)
    ramp = np.array([[0.0, 0.5, 1.0]])
    part = rng.integers(0, 6, (6, 7)) / 5
    poster = np.round(texture(rng, 30, 40) * 5) / 5
    t = [
        # the statement's example: 0.4 * T + 0.1 scores 1, a flat window 0, a falling one is negative
        {"image": np.array([[0.1, 0.3, 0.5, 0.5], [0.7, 0.7, 0.7, 0.3]]), "template": ramp},
        # a 1x1 template is flat, and so is every window
        {"image": rng.integers(0, 6, (4, 5)) / 5, "template": np.array([[0.6]])},
        # a constant template on a busy image
        {"image": rng.integers(0, 6, (9, 8)) / 5, "template": np.full((3, 3), 0.7)},
        # template as tall as the image: a paler, brighter copy (+1) next to its negative (-1)
        {"image": np.hstack([0.5 * part + 0.3, 1 - part]), "template": part},
        # template as large as the image: a single score
        {"image": 0.9 - 0.6 * ramp.T, "template": ramp.T},
        # a posterised image: many exactly constant windows, at values that are not dyadic
        {"image": poster, "template": np.array([[0.2, 0.8, 0.2], [0.4, 0.6, 1.0]])},
        # a constant image under a busy template
        {"image": np.full((12, 9), 0.7), "template": rng.integers(0, 6, (4, 4)) / 5},
        match(rng, 20, 25, 5, 4, 1.0, 0.0, noise=0.03),
        match(rng, 64, 80, 12, 10, 0.5, 0.45, flat=[(1.0, 20, 25)]),
        match(rng, 150, 200, 30, 24, 0.7, -0.1, flat=[(0.0, 50, 40), (1.0, 31, 60)]),
        match(rng, 300, 400, 40, 56, 1.25, -0.3, noise=0.03),
        match(rng, 512, 512, 64, 48, 0.5, 0.45, noise=0.03, flat=[(1.0, 150, 100), (0.7, 70, 60)]),
        # the largest sizes: a small, a medium and a huge template
        match(rng, 1024, 1024, 9, 12, 0.6, 0.35, flat=[(1.0, 40, 30)]),
        match(rng, 960, 1024, 128, 128, 0.7, -0.1, noise=0.03, flat=[(1.0, 300, 200), (0.0, 140, 400)]),
        match(rng, 1024, 1000, 420, 460, 0.5, 0.45, noise=0.03, flat=[(1.0, 450, 480)]),
    ]
    # illustrative sample (F-007): the template was cut in full sun, then a shadow fell on the house
    g = demo.gray()
    shade = np.where(np.arange(g.shape[1]) < 100, 0.4, 1.0)
    t.append({"image": np.clip(g * shade + np.random.default_rng(1).normal(0, 0.02, g.shape), 0, 1), "template": g[42:98, 24:82].copy()})
    return t
