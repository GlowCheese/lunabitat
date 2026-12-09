# The reference's recipe, stopped after 40 epochs instead of 400: correct gradients, undertrained.
import numpy as np

EPOCHS, BATCH, LR, MOMENTUM = 40, 32, 0.1, 0.9


def gradients(x, onehot, w1, b1, w2, b2):
    """Mean cross-entropy of a batch and its gradient with respect to every parameter."""
    a = x @ w1 + b1  # (B, H) what goes into the ReLU
    h = np.maximum(a, 0)
    z = h @ w2 + b2  # (B, C) scores
    z = z - z.max(axis=1, keepdims=True)  # softmax does not change, exp cannot overflow
    p = np.exp(z)
    p /= p.sum(axis=1, keepdims=True)
    loss = -np.log((p * onehot).sum(axis=1)).mean()
    dz = (p - onehot) / len(x)  # dL/dz
    dh = dz @ w2.T  # back through the output layer
    da = dh * (a > 0)  # back through the ReLU: only where it let the input through
    return loss, (x.T @ da, da.sum(axis=0), h.T @ dz, dz.sum(axis=0))


def solve(points, labels, classes, hidden):
    rng = np.random.default_rng(0)
    n = len(points)
    onehot = np.eye(classes)[labels]
    params = [rng.normal(0, 1.0, (2, hidden)), np.zeros(hidden),  # random, or every unit would stay the same
              rng.normal(0, np.sqrt(2 / hidden), (hidden, classes)), np.zeros(classes)]
    velocity = [np.zeros_like(p) for p in params]
    for epoch in range(EPOCHS):
        lr = LR * (1 - epoch / EPOCHS)
        order = rng.permutation(n)
        for s in range(0, n, BATCH):
            b = order[s:s + BATCH]
            _, grads = gradients(points[b], onehot[b], *params)
            for p, v, g in zip(params, velocity, grads):
                v *= MOMENTUM
                v -= lr * g
                p += v
    return np.concatenate([p.ravel() for p in params])
