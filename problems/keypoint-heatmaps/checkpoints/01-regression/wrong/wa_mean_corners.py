import numpy as np


def solve(train_images, train_points, test_images):
    # No learning at all: every test picture gets the average training card. A model that
    # ignores the picture scores this much, and a network that has not trained scores no more.
    return np.repeat(train_points.mean(axis=0, keepdims=True), len(test_images), axis=0)
