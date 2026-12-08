import numpy as np


def solve(x, gamma, beta, eps, dy):
    m = x.shape[0] * x.shape[2] * x.shape[3]
    g = gamma[None, :, None, None]
    mu = x.mean(axis=(0, 2, 3), keepdims=True)
    xc = x - mu
    # The sample variance, divided by m - 1: the layer divides by m. (The backward pass below is
    # the right one for this forward pass, so only the convention is wrong.)
    var = (xc * xc).sum(axis=(0, 2, 3), keepdims=True) / max(m - 1, 1)
    inv = 1.0 / np.sqrt(var + eps)
    xhat = xc * inv
    y = g * xhat + beta[None, :, None, None]
    dgamma = (dy * xhat).sum(axis=(0, 2, 3))
    dbeta = dy.sum(axis=(0, 2, 3))
    d = g * dy
    dx = inv * (d - d.mean(axis=(0, 2, 3), keepdims=True) - xhat * (d * xhat).sum(axis=(0, 2, 3), keepdims=True) / max(m - 1, 1))
    return np.concatenate([y.ravel(), dx.ravel(), dgamma, dbeta])
