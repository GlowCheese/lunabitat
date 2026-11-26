import numpy as np


def solve(train_images, train_labels):
    # No training: each class's template is its mean image (nearest class mean is a linear classifier,
    # |x - m|^2 = |x|^2 - 2 x.m + |m|^2). A mean says what a class looks like, not what tells it from the others.
    n = len(train_images)
    x = train_images.reshape(n, -1) / 255.0
    means = np.stack([x[train_labels == k].mean(axis=0) for k in range(10)], axis=1)
    return np.vstack([means, -0.5 * (means * means).sum(axis=0)])
