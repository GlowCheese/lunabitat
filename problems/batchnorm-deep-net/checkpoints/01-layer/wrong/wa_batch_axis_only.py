import numpy as np


def solve(x, gamma, beta, eps, dy):
    # The fully connected formula applied to a feature map: statistics over the batch axis alone,
    # so every pixel position of a channel gets a mean and a variance of its own. A convolution
    # treats all positions alike, and its normalisation has to as well: one mean per channel.
    g = gamma[None, :, None, None]
    mu = x.mean(axis=0, keepdims=True)
    var = x.var(axis=0, keepdims=True)
    inv = 1.0 / np.sqrt(var + eps)
    xhat = (x - mu) * inv
    y = g * xhat + beta[None, :, None, None]
    dgamma = (dy * xhat).sum(axis=(0, 2, 3))
    dbeta = dy.sum(axis=(0, 2, 3))
    d = g * dy
    dx = inv * (d - d.mean(axis=0, keepdims=True) - xhat * (d * xhat).mean(axis=0, keepdims=True))
    return np.concatenate([y.ravel(), dx.ravel(), dgamma, dbeta])
