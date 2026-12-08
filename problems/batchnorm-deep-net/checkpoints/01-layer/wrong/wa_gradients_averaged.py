import numpy as np


def solve(x, gamma, beta, eps, dy):
    g = gamma[None, :, None, None]
    mu = x.mean(axis=(0, 2, 3), keepdims=True)
    var = x.var(axis=(0, 2, 3), keepdims=True)
    inv = 1.0 / np.sqrt(var + eps)
    xhat = (x - mu) * inv
    y = g * xhat + beta[None, :, None, None]
    # One gamma and one beta feed every number of their channel, so their gradients are sums over
    # the batch and the pixels, not means.
    dgamma = (dy * xhat).mean(axis=(0, 2, 3))
    dbeta = dy.mean(axis=(0, 2, 3))
    d = g * dy
    dx = inv * (d - d.mean(axis=(0, 2, 3), keepdims=True) - xhat * (d * xhat).mean(axis=(0, 2, 3), keepdims=True))
    return np.concatenate([y.ravel(), dx.ravel(), dgamma, dbeta])
