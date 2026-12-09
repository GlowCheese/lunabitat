# The reference, but a row without background gets a fixed 10**6 as its squared distance: answers
# on a large image with background in one corner only are larger than that.
import numpy as np


def row_distance(mask, far):
    """Distance from every pixel to the nearest background pixel of its own row, `far` if the row has none."""
    w = mask.shape[1]
    x = np.arange(w)
    left = np.maximum.accumulate(np.where(mask, -far, x), axis=1)
    right = np.minimum.accumulate(np.where(mask, 2 * far, x)[:, ::-1], axis=1)[:, ::-1]
    return np.minimum(np.minimum(x - left, right - x), far)


def solve(mask):
    h, w = mask.shape
    far = h + w  # farther than any pixel of the image, so far * far is above every answer
    g = row_distance(mask, far)
    out = []
    for f in np.where(mask.all(1)[:, None], 10**6, g * g).T.tolist():
        # the lower envelope: parabola v[k] is the lowest one on rows z[k] .. z[k + 1] - 1
        v = [0] * h
        z = [0] * (h + 1)
        k = 0
        for q in range(1, h):
            a = f[q] + q * q
            while True:
                p = v[k]
                # the first row where parabola q is below parabola p
                s = (a - f[p] - p * p) // (2 * (q - p)) + 1
                if s > z[k] or k == 0:
                    break
                k -= 1  # p is hidden by q and the parabola before it
            if s <= 0:
                v[0] = q
            elif s < h:
                k += 1
                v[k] = q
                z[k] = s
        z[k + 1] = h
        d = [0] * h
        k = 0
        for y in range(h):
            if z[k + 1] == y:
                k += 1
            p = v[k]
            d[y] = (y - p) * (y - p) + f[p]
        out.append(d)
    return np.array(out, dtype=np.int64).T
