import numpy as np


def solve(points, labels, classes, hidden):
    # Correct backpropagation from all-zero weights, which is fine for softmax regression and fatal
    # here: with W2 = 0 no gradient reaches the hidden layer, with h = 0 none reaches W2. Only b2 moves.
    rng = np.random.default_rng(0)
    n = len(points)
    onehot = np.eye(classes)[labels]
    w1, b1 = np.zeros((2, hidden)), np.zeros(hidden)
    w2, b2 = np.zeros((hidden, classes)), np.zeros(classes)
    params = [w1, b1, w2, b2]
    velocity = [np.zeros_like(p) for p in params]
    for epoch in range(100):
        lr = 0.1 * (1 - epoch / 100)
        order = rng.permutation(n)
        for s in range(0, n, 32):
            b = order[s:s + 32]
            x = points[b]
            a = x @ w1 + b1
            h = np.maximum(a, 0)
            z = h @ w2 + b2
            p = np.exp(z - z.max(axis=1, keepdims=True))
            p /= p.sum(axis=1, keepdims=True)
            dz = (p - onehot[b]) / len(b)
            da = (dz @ w2.T) * (a > 0)
            grads = [x.T @ da, da.sum(axis=0), h.T @ dz, dz.sum(axis=0)]
            for q, v, g in zip(params, velocity, grads):
                v *= 0.9
                v -= lr * g
                q += v
    return np.concatenate([q.ravel() for q in params])
