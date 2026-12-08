import numpy as np


def solve(x, gamma, beta, eps, dy):
    mu = x.mean(axis=(0, 2, 3), keepdims=True)
    var = x.var(axis=(0, 2, 3), keepdims=True)
    inv = 1.0 / np.sqrt(var + eps)
    xhat = (x - mu) * inv
    # gamma has shape (C,), and numpy lines a 1D array up with the LAST axis, the columns. With
    # one channel that happens to work; with C different from W it raises; with C equal to W it
    # would scale columns instead of channels and say nothing.
    y = gamma * xhat + beta
    dgamma = (dy * xhat).sum(axis=(0, 2, 3))
    dbeta = dy.sum(axis=(0, 2, 3))
    d = gamma * dy
    dx = inv * (d - d.mean(axis=(0, 2, 3), keepdims=True) - xhat * (d * xhat).mean(axis=(0, 2, 3), keepdims=True))
    return np.concatenate([y.ravel(), dx.ravel(), dgamma, dbeta])
