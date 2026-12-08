import numpy as np


# No network: the most frequent class and the average box of the training pictures, for every
# test picture. What a model that has learnt nothing about the picture would say.
def solve(train_images, train_boxes, train_classes, test_images):
    cls = np.bincount(train_classes).argmax()
    row = np.concatenate([[cls], train_boxes.mean(axis=0)])
    return np.tile(row, (len(test_images), 1))
