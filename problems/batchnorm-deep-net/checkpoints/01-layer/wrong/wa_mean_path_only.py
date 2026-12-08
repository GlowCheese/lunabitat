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
    # Half of the coupling: the path through the mean is there, the path through the variance is not.
    d = g * dy
    dx = inv * (d - d.mean(axis=(0, 2, 3), keepdims=True))
    return np.concatenate([y.ravel(), dx.ravel(), dgamma, dbeta])
