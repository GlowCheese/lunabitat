import numpy as np


def solve(image, centers, iters):
    # plain Python over every pixel and every centre: H·W·K steps of the interpreter per round
    pixels = image.reshape(-1, 3).tolist()
    c = centers.tolist()
    k = len(c)
    labels = [0] * len(pixels)
    for _ in range(iters):
        total = [[0, 0, 0] for _ in range(k)]
        count = [0] * k
        for i, (r, g, b) in enumerate(pixels):
            best, best_d = 0, float("inf")
            for j, (cr, cg, cb) in enumerate(c):
                d = (r - cr) ** 2 + (g - cg) ** 2 + (b - cb) ** 2
                if d < best_d:
                    best, best_d = j, d
            labels[i] = best
            count[best] += 1
            t = total[best]
            t[0] += r
            t[1] += g
            t[2] += b
        c = [[v / count[j] for v in total[j]] if count[j] else c[j] for j in range(k)]
    return np.array(c, dtype=np.float64)[labels].reshape(image.shape)
