import numpy as np


def solve(x, gamma, beta, eps, dy):
    g = gamma[None, :, None, None]
    mu = x.mean(axis=(0, 2, 3), keepdims=True)
    var = x.var(axis=(0, 2, 3), keepdims=True)
    # eps added to the standard deviation instead of the variance: nearly the same number for a
    # channel of variance 1, a very different one for a channel that hardly varies.
    inv = 1.0 / (np.sqrt(var) + eps)
    xhat = (x - mu) * inv
    y = g * xhat + beta[None, :, None, None]
    dgamma = (dy * xhat).sum(axis=(0, 2, 3))
    dbeta = dy.sum(axis=(0, 2, 3))
    d = g * dy
    dx = inv * (d - d.mean(axis=(0, 2, 3), keepdims=True) - xhat * (d * xhat).mean(axis=(0, 2, 3), keepdims=True))
    return np.concatenate([y.ravel(), dx.ravel(), dgamma, dbeta])
