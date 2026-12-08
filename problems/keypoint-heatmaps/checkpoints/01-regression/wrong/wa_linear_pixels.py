import numpy as np

RIDGE = 1.0  # weight decay of the least-squares fit


def solve(train_images, train_points, test_images):
    # The mistake: no convolutions, no network. Each of the eight coordinates is a weighted sum
    # of the 9216 pixels plus a bias, fitted by ridge regression (exactly, in closed form). Every
    # weight is tied to one pixel, as in the linear classifier of linear-to-cnn, and the card is
    # somewhere else in every picture. The fit is perfect on the training pictures; on new ones
    # it finds roughly where the bright card is (about 10 pixels off) and none of its corners.
    x = train_images.reshape(len(train_images), -1) / 255.0
    mean = x.mean(axis=0)
    x = x - mean
    y = train_points.reshape(len(train_points), 8).astype(np.float64)
    bias = y.mean(axis=0)
    # more pixels than pictures: solve the small system, w = x.T @ inv(x @ x.T + ridge) @ y
    w = x.T @ np.linalg.solve(x @ x.T + RIDGE * np.eye(len(x)), y - bias)
    x_test = test_images.reshape(len(test_images), -1) / 255.0 - mean
    return (x_test @ w + bias).reshape(-1, 4, 2)
