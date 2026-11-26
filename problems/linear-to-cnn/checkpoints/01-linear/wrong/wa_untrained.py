import numpy as np


def solve(train_images, train_labels):
    # Initialises the weights and returns them: the training loop was never written.
    d = train_images[0].size
    return np.random.default_rng(0).normal(0, 0.01, (d + 1, 10))
