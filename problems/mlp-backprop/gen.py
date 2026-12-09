import numpy as np

N_TRAIN_PER_CLASS = 400
N_TEST = 2000
TURNS = 1.25  # how far an arm winds between its inner and its outer end, in full turns
R_INNER = 0.1  # the arms start this far from the centre and end at radius 1
NOISE = 0.02  # standard deviation of the scatter around an arm, per coordinate

# (seed, number of classes, hidden units)
TESTS = ((301, 3, 24), (302, 4, 32), (303, 5, 40))


def spiral(rng, n, arm_of_class, start, direction):
    """n points on interleaved spiral arms, as many on each arm (give or take one), in random order."""
    classes = len(arm_of_class)
    labels = rng.permutation(np.arange(n) % classes)
    t = np.sqrt(rng.uniform(0, 1, n))  # more points towards the outer end, where an arm is longer
    radius = R_INNER + (1 - R_INNER) * t
    angle = start + 2 * np.pi * arm_of_class[labels] / classes + direction * 2 * np.pi * TURNS * t
    points = radius[:, None] * np.stack([np.cos(angle), np.sin(angle)], axis=1)
    return points + rng.normal(0, NOISE, points.shape), labels.astype(np.int64)


def tests():
    out = []
    for seed, classes, hidden in TESTS:
        rng = np.random.default_rng(seed)
        arm_of_class = rng.permutation(classes)  # class ids are dealt to the arms anew in every test
        start = rng.uniform(0, 2 * np.pi)  # and the whole spiral is turned,
        direction = rng.choice([-1, 1])  # winding one way or the other
        points, labels = spiral(rng, N_TRAIN_PER_CLASS * classes, arm_of_class, start, direction)
        test_points, test_labels = spiral(rng, N_TEST, arm_of_class, start, direction)
        out.append({
            "points": points, "labels": labels, "classes": classes, "hidden": hidden,
            "_test_points": test_points, "_test_labels": test_labels,
        })
    return out
