import numpy as np


def solve(points, labels, classes, hidden):
    # Gradients summed over the whole training set instead of averaged, so a learning rate of
    # 0.5 is really one of several hundred: after one step the scores are past what exp can hold,
    # and the raw exp turns them into inf / inf = NaN.
    rng = np.random.default_rng(0)
    onehot = np.eye(classes)[labels]
    w1, b1 = rng.normal(0, 1.0, (2, hidden)), np.zeros(hidden)
    w2, b2 = rng.normal(0, np.sqrt(2 / hidden), (hidden, classes)), np.zeros(classes)
    params = [w1, b1, w2, b2]
    for step in range(500):
        a = points @ w1 + b1
        h = np.maximum(a, 0)
        p = np.exp(h @ w2 + b2)
        p /= p.sum(axis=1, keepdims=True)
        dz = p - onehot
        da = (dz @ w2.T) * (a > 0)
        grads = [points.T @ da, da.sum(axis=0), h.T @ dz, dz.sum(axis=0)]
        for q, g in zip(params, grads):
            q -= 0.5 * g
    return np.concatenate([q.ravel() for q in params])
