import numpy as np


def solve(points, labels, classes, hidden):
    # Softmax regression on the two coordinates, written into the network's layout exactly:
    # x = relu(x) - relu(-x), so four hidden units carry a linear classifier and the rest stay zero.
    # Straight cuts through the plane cannot follow arms that wind around each other.
    n = len(points)
    x = np.hstack([points, np.ones((n, 1))])
    onehot = np.eye(classes)[labels]
    w = np.zeros((3, classes))
    for step in range(3000):
        z = x @ w
        p = np.exp(z - z.max(axis=1, keepdims=True))
        p /= p.sum(axis=1, keepdims=True)
        w -= 1.0 * x.T @ (p - onehot) / n
    w1 = np.zeros((2, hidden))
    w2 = np.zeros((hidden, classes))
    w1[0, 0], w1[0, 1], w1[1, 2], w1[1, 3] = 1, -1, 1, -1
    w2[0], w2[1], w2[2], w2[3] = w[0], -w[0], w[1], -w[1]
    return np.concatenate([w1.ravel(), np.zeros(hidden), w2.ravel(), w[2]])
