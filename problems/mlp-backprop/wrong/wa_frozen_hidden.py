import numpy as np


def solve(points, labels, classes, hidden):
    # The gradient stops at the output layer: W2 and b2 are trained, W1 and b1 stay as they were
    # initialised. This is softmax regression on random features. The biases are random too, so the
    # units' lines lie all over the picture: the best start this mistake can have, and it still
    # leaves a quarter of the points wrong.
    rng = np.random.default_rng(0)
    n = len(points)
    onehot = np.eye(classes)[labels]
    w1, b1 = rng.normal(0, 1.0, (2, hidden)), rng.normal(0, 0.5, hidden)
    w2, b2 = rng.normal(0, np.sqrt(2 / hidden), (hidden, classes)), np.zeros(classes)
    params = [w2, b2]
    velocity = [np.zeros_like(p) for p in params]
    for epoch in range(400):
        lr = 0.1 * (1 - epoch / 400)
        order = rng.permutation(n)
        for s in range(0, n, 32):
            b = order[s:s + 32]
            h = np.maximum(points[b] @ w1 + b1, 0)
            z = h @ w2 + b2
            p = np.exp(z - z.max(axis=1, keepdims=True))
            p /= p.sum(axis=1, keepdims=True)
            dz = (p - onehot[b]) / len(b)
            grads = [h.T @ dz, dz.sum(axis=0)]
            for q, v, g in zip(params, velocity, grads):
                v *= 0.9
                v -= lr * g
                q += v
    return np.concatenate([w1.ravel(), b1, w2.ravel(), b2])
