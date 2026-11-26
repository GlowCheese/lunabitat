import numpy as np

EPOCHS, BATCH, LR = 60, 100, 0.5


def solve(train_images, train_labels):
    n = len(train_images)
    x = np.hstack([train_images.reshape(n, -1) / 255.0, np.ones((n, 1))])  # a constant 1: its weights are the bias
    onehot = np.eye(10)[train_labels]
    w = np.zeros((x.shape[1], 10))
    rng = np.random.default_rng(0)
    for epoch in range(EPOCHS):
        lr = LR * (1 - epoch / EPOCHS)
        order = rng.permutation(n)
        for s in range(0, n, BATCH):
            b = order[s:s + BATCH]
            z = x[b] @ w
            p = np.exp(z - z.max(axis=1, keepdims=True))
            p /= p.sum(axis=1, keepdims=True)
            w -= lr * x[b].T @ (p - onehot[b]) / len(b)  # dL/dz = p - onehot
    return w
