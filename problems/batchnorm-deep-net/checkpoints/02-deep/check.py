import numpy as np

NEED = 0.97  # accuracy on the hidden test pictures
LAYERS, WIDTH, POOL_AFTER = 20, 16, (6, 13)  # the judge's network: 20 convolutions, 16 channels, no shortcuts
SIZE = 9 * WIDTH + 2 * WIDTH + (LAYERS - 1) * (9 * WIDTH * WIDTH + 2 * WIDTH) + 10 * WIDTH + 10


def unpack(w):
    """The flat array as [(K, a, b) per layer], W, c."""
    layers, at = [], 0
    for l in range(LAYERS):
        c_in = 1 if l == 0 else WIDTH
        k = w[at:at + WIDTH * c_in * 9].reshape(WIDTH, c_in, 3, 3)
        at += k.size
        layers.append((k, w[at:at + WIDTH], w[at + WIDTH:at + 2 * WIDTH]))
        at += 2 * WIDTH
    return layers, w[at:at + WIDTH * 10].reshape(WIDTH, 10), w[at + WIDTH * 10:]


def forward(images, w):
    """The judge's network on a batch of uint8 pictures (N, 28, 28): the class scores (N, 10)."""
    layers, head, bias = unpack(np.asarray(w, dtype=np.float64))
    x = (images / 51.0 - 1.0)[..., None]  # (N, H, W, channels)
    with np.errstate(all="ignore"):  # finite but huge weights may still overflow here
        for l, (k, a, b) in enumerate(layers):
            n, h, wd, c_in = x.shape
            xp = np.pad(x, ((0, 0), (1, 1), (1, 1), (0, 0)))
            cols = np.concatenate([xp[:, u:u + h, v:v + wd] for u in range(3) for v in range(3)], axis=3)  # im2col
            z = (cols.reshape(-1, 9 * c_in) @ k.transpose(2, 3, 1, 0).reshape(9 * c_in, WIDTH)).reshape(n, h, wd, WIDTH)
            x = np.maximum(a * z + b, 0)
            if l + 1 in POOL_AFTER:
                x = x.reshape(n, h // 2, 2, wd // 2, 2, WIDTH).max(axis=(2, 4))
        return x.max(axis=(1, 2)) @ head + bias


def predict(images, w, chunk=100):
    z = np.concatenate([forward(images[s:s + chunk], w) for s in range(0, len(images), chunk)])
    return np.nan_to_num(z, nan=-np.inf).argmax(axis=1)


def check(expected, got, args):
    images, truth = args["_test_images"], args["_test_labels"]
    score = {"correct": 0, "total": len(truth), "need": NEED}
    if got.shape != (SIZE,):
        return False, f"wrong shape: expected {(SIZE,)} (K, a, b of the {LAYERS} layers, then W and c, flattened and joined), got {got.shape}", score
    if got.dtype.kind not in "fiub":
        return False, f"wrong type: expected real numbers, got {got.dtype}", score
    if not np.isfinite(got.astype(np.float64)).all():
        return False, "the weights contain NaN or infinity", score
    pred = predict(images, got)
    correct = pred == truth
    score["correct"] = int(correct.sum())
    if correct.mean() < NEED:
        i = int(np.argmin(correct))
        return False, f"accuracy {correct.mean():.1%} (need {NEED:.0%}); e.g. test picture {i}: the network says class {pred[i]}, it is class {truth[i]}", score
    return True, "", score
