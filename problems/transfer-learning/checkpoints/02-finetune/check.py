import numpy as np

NEED = 0.87  # accuracy on the hidden test pictures
WIDTHS = (16, 32, 64, 128)  # channels of the four blocks
FEATURES, WAYS = WIDTHS[-1], 20
EPS = 1e-5
BACKBONE = sum(9 * c * c_in + 4 * c for c, c_in in zip(WIDTHS, (1, *WIDTHS[:-1])))  # 97 872
SIZE = BACKBONE + (FEATURES + 1) * WAYS  # 100 452


def unpack(flat):
    """The hand-in as [(K, gamma, beta, mean, var) per block], W (128, 20), c (20,)."""
    blocks, at, c_in = [], 0, 1
    for c in WIDTHS:
        k = flat[at:at + c * c_in * 9].reshape(c, c_in, 3, 3)
        at += k.size
        blocks.append((k, *(flat[at + i * c:at + (i + 1) * c] for i in range(4))))
        at += 4 * c
        c_in = c
    return blocks, flat[at:at + FEATURES * WAYS].reshape(FEATURES, WAYS), flat[at + FEATURES * WAYS:]


def scores(images, flat, chunk=250):
    """The judge's network on uint8 pictures (N, 32, 32): the class scores (N, 20), in float64.
    The backbone exactly as the overview defines it, then f @ W + c."""
    blocks, w, c = unpack(np.asarray(flat, dtype=np.float64))
    out = []
    with np.errstate(all="ignore"):  # finite but huge weights may still overflow here
        for s in range(0, len(images), chunk):
            x = (images[s:s + chunk] / 51.0 - 1.0)[..., None]  # (N, H, W, channels)
            for l, (k, gamma, beta, mean, var) in enumerate(blocks):
                n, h, wd, c_in = x.shape
                xp = np.pad(x, ((0, 0), (1, 1), (1, 1), (0, 0)))
                cols = np.concatenate([xp[:, u:u + h, v:v + wd] for u in range(3) for v in range(3)], axis=3)  # im2col
                z = (cols.reshape(-1, 9 * c_in) @ k.transpose(2, 3, 1, 0).reshape(9 * c_in, -1)).reshape(n, h, wd, -1)
                x = np.maximum(gamma * (z - mean) / np.sqrt(var + EPS) + beta, 0)
                if l < len(blocks) - 1:
                    x = x.reshape(n, h // 2, 2, wd // 2, 2, -1).max(axis=(2, 4))
            out.append(x.max(axis=(1, 2)) @ w + c)
    return np.concatenate(out)


def problem_with(got):
    """Why a hand-in cannot be run at all, or None."""
    if got.shape != (SIZE,):
        return (f"wrong shape: expected {(SIZE,)} (the {BACKBONE} numbers of the backbone in the overview's layout, "
                f"then W as {FEATURES * WAYS} and c as {WAYS}), got {got.shape}")
    if got.dtype.kind not in "fiub":
        return f"wrong type: expected real numbers, got {got.dtype}"
    flat = got.astype(np.float64)
    if not np.isfinite(flat).all():
        return "the hand-in contains NaN or infinity"
    for l, (_, _, _, _, var) in enumerate(unpack(flat)[0]):
        if (var < 0).any():
            return f"block {l + 1}: a running variance is negative, so this is not where the variances go (the order is K, gamma, beta, mean, variance)"
    return None


def predict(images, got):
    return np.nan_to_num(scores(images, got), nan=-np.inf).argmax(axis=1)


def check(expected, got, args):
    images, truth = args["_test_images"], args["_test_labels"]
    score = {"correct": 0, "total": len(truth), "need": NEED}
    trouble = problem_with(got)
    if trouble:
        return False, trouble, score
    pred = predict(images, got)
    correct = pred == truth
    score["correct"] = int(correct.sum())
    if correct.mean() < NEED:
        i = int(np.argmin(correct))
        return False, f"accuracy {correct.mean():.1%} (need {NEED:.0%}); e.g. test picture {i}: the network says class {pred[i]}, it is class {truth[i]}", score
    return True, "", score
