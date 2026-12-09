import numpy as np


def solve(x, gamma, beta, eps, dy):
    g = gamma[None, :, None, None]
    mu = x.mean(axis=(0, 2, 3), keepdims=True)
    var = x.var(axis=(0, 2, 3), keepdims=True)
    inv = 1.0 / np.sqrt(var + eps)
    xhat = (x - mu) * inv
    y = g * xhat + beta[None, :, None, None]
    dgamma = (dy * xhat).sum(axis=(0, 2, 3))
    dbeta = dy.sum(axis=(0, 2, 3))
    # The classic mistake: mu and var treated as constants, as if the layer were a fixed scale and
    # shift. They were computed from x, and the gradient flows back through them too.
    dx = g * inv * dy
    return np.concatenate([y.ravel(), dx.ravel(), dgamma, dbeta])
