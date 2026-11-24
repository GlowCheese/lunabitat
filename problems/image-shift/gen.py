import numpy as np

import demo


def texture(rng, h, w):
    f = np.fft.fft2(rng.normal(0, 1, (h, w)))
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    img = np.real(np.fft.ifft2(f / (1 + 40 * np.sqrt(fx**2 + fy**2)) ** 1.5))
    img -= img.min()
    return img / img.max()


def tests():
    rng = np.random.default_rng(43)
    t = []
    big = np.random.default_rng(0).uniform(0, 1, (80, 80))
    t.append({"a": big[10:74, 10:74], "b": big[13:77, 5:69]})
    for h, w, noise in [(64, 64, 0.02), (100, 150, 0.05), (128, 128, 0.1), (256, 320, 0.05), (512, 512, 0.08), (1024, 1024, 0.05)]:
        dy, dx = int(rng.integers(-h // 4, h // 4 + 1)), int(rng.integers(-w // 4, w // 4 + 1))
        pad_y, pad_x = h // 4 + 1, w // 4 + 1
        src = texture(rng, h + 2 * pad_y, w + 2 * pad_x)
        a = src[pad_y : pad_y + h, pad_x : pad_x + w]
        b = src[pad_y + dy : pad_y + dy + h, pad_x + dx : pad_x + dx + w]
        t.append({"a": np.clip(a + rng.normal(0, noise, a.shape), 0, 1), "b": np.clip(b + rng.normal(0, noise, b.shape), 0, 1)})
    # illustrative sample (F-007)
    g = demo.gray(160, 200)
    t.append({"a": g[20:116, 30:158], "b": g[26:122, 21:149]})
    return t
