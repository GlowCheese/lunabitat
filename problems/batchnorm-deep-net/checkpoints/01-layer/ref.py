import numpy as np


def solve(x, gamma, beta, eps, dy):
    m = x.shape[0] * x.shape[2] * x.shape[3]  # how many numbers one channel has in this batch
    per_channel = lambda a: a[None, :, None, None]

    # forward: every channel is centred and scaled with its own statistics over the batch
    mu = x.mean(axis=(0, 2, 3), keepdims=True)
    xc = x - mu
    var = (xc * xc).mean(axis=(0, 2, 3), keepdims=True)  # divided by m, not m - 1
    inv = 1.0 / np.sqrt(var + eps)
    xhat = xc * inv
    y = per_channel(gamma) * xhat + per_channel(beta)

    # backward: gamma and beta are an ordinary scale and shift ...
    dgamma = (dy * xhat).sum(axis=(0, 2, 3))
    dbeta = dy.sum(axis=(0, 2, 3))
    # ... but mu and var were computed from x, so every x of the channel reaches every y of it.
    # With g = gamma * dy, the gradient arriving at xhat, the three paths (direct, through mu,
    # through var) add up to: g minus its mean, minus its component along xhat.
    g = per_channel(gamma) * dy
    dx = inv * (g - g.mean(axis=(0, 2, 3), keepdims=True) - xhat * (g * xhat).mean(axis=(0, 2, 3), keepdims=True))
    return np.concatenate([y.ravel(), dx.ravel(), dgamma, dbeta])
