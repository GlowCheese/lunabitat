import numpy as np


# Four columns instead of five: boxes without their class. (The boxes are the average box of the
# training pictures; the shape is the mistake.)
def solve(train_images, train_boxes, train_classes, test_images):
    return np.tile(train_boxes.mean(axis=0), (len(test_images), 1))
