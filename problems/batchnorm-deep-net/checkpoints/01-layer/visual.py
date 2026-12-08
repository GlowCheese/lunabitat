import numpy as np

PICTURES = 4  # items of the batch drawn, each with its channel 0
CHANNELS = 3  # channels listed in the numbers


def _split(flat, args):
    """The flat output as (y, dx, dgamma, dbeta), or None when it does not have the right length."""
    x = args["x"]
    c = x.shape[1]
    if flat is None or np.shape(flat) != (2 * x.size + 2 * c,):
        return None
    flat = np.asarray(flat, dtype=np.float64)
    return flat[: x.size].reshape(x.shape), flat[x.size : 2 * x.size].reshape(x.shape), flat[2 * x.size : 2 * x.size + c], flat[2 * x.size + c :]


def _maps(v, a, name):
    """Channel 0 of the first few items of a batch (N, C, H, W)."""
    return [p for n in range(min(PICTURES, a.shape[0])) for p in v.auto(a[n, 0], f"{name}[{n}, 0]")]


def _outputs(v, parts):
    y, dx, dgamma, dbeta = parts
    numbers = f"dgamma = {v.as_text(dgamma[:8])}\ndbeta = {v.as_text(dbeta[:8])}" + ("\n(first 8 channels)" if len(dgamma) > 8 else "")
    return _maps(v, y, "y") + _maps(v, dx, "dx") + [v.text(numbers, "dgamma, dbeta")]


def _statistics(v, x, name):
    c = min(CHANNELS, x.shape[1])
    return f"{name}: mean {v.as_text(x.mean(axis=(0, 2, 3))[:c])}, variance {v.as_text(x.var(axis=(0, 2, 3))[:c])}"


def render(args, expected, got, v):
    """The layer's input and the gradient coming in, then its output and the gradients going out:
    channel 0 of the first few items of the batch, and the per-channel numbers."""
    x, dy = args["x"], args["dy"]
    layer = (f"x {x.shape}\ngamma = {v.as_text(args['gamma'][:8])}\nbeta = {v.as_text(args['beta'][:8])}\neps = {args['eps']:g}\n"
             + _statistics(v, x, "x, per channel"))
    rows = [{"label": "Input: the batch (channel 0 of its first items) and the gradient of the loss with respect to the output",
             "panels": [v.text(layer, "layer")] + _maps(v, x, "x") + _maps(v, dy, "dy")}]
    want = _split(expected, args)
    if want is not None:
        rows.append({"label": "Expected", "panels": _outputs(v, want)})
    if got is not None:
        mine = _split(got, args)
        if mine is None:
            rows.append({"label": "Yours", "panels": [v.text(f"a flat array of {2 * x.size + 2 * x.shape[1]} numbers was expected, yours has shape {np.shape(got)}", "Yours")]})
        else:
            rows.append({"label": "Yours", "panels": _outputs(v, mine)})
            notes = [_statistics(v, mine[0], "your y, per channel") + f"  (it should be beta and gamma² · var / (var + eps))",
                     f"your dx summed over each channel: {v.as_text(mine[1].sum(axis=(0, 2, 3))[:CHANNELS])}  (it should be 0)"]
            panels = [v.text("\n".join(notes), "Two checks that need no answer")]
            if want is not None:
                for n in range(min(PICTURES, x.shape[0])):
                    for p in v.diff(want[1][n, 0], mine[1][n, 0]):
                        panels.append({**p, "title": f"|dx − yours|[{n}, 0]"})
            rows.append({"label": "Checks", "panels": panels})
    return rows
