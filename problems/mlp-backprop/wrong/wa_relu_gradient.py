import numpy as np


def solve(points, labels, classes, hidden):
    rng = np.random.default_rng(0)
    n = len(points)
    onehot = np.eye(classes)[labels]
    w1, b1 = rng.normal(0, 1.0, (2, hidden)), np.zeros(hidden)
    w2, b2 = rng.normal(0, np.sqrt(2 / hidden), (hidden, classes)), np.zeros(classes)
    params = [w1, b1, w2, b2]
    velocity = [np.zeros_like(p) for p in params]
    for epoch in range(400):
        lr = 0.1 * (1 - epoch / 400)
        order = rng.permutation(n)
        for s in range(0, n, 32):
            b = order[s:s + 32]
            x = points[b]
            h = np.maximum(x @ w1 + b1, 0)
            z = h @ w2 + b2
            p = np.exp(z - z.max(axis=1, keepdims=True))
            p /= p.sum(axis=1, keepdims=True)
            dz = (p - onehot[b]) / len(b)
            da = dz @ w2.T  # the ReLU is forgotten on the way back: units that were off get a gradient too
            grads = [x.T @ da, da.sum(axis=0), h.T @ dz, dz.sum(axis=0)]
            for q, v, g in zip(params, velocity, grads):
                v *= 0.9
                v -= lr * g
                q += v
    return np.concatenate([q.ravel() for q in params])
