import numpy as np

SHOWN = 3  # channels drawn per array
KERNELS = 6  # kernels drawn per weight array


def _split(flat, args):
    """The flat output as (dx, dw, db), or None when it does not have the right length."""
    x, w = args["x"], args["w"]
    if flat is None or np.shape(flat) != (x.size + w.size + w.shape[0],):
        return None
    flat = np.asarray(flat, dtype=np.float64)
    return flat[: x.size].reshape(x.shape), flat[x.size : x.size + w.size].reshape(w.shape), flat[x.size + w.size :]


def _maps(v, a, name):
    """The first item of a batch (N, C, H, W), channel by channel."""
    return [p for c in range(min(SHOWN, a.shape[1])) for p in v.auto(a[0, c], f"{name}[0, {c}]")]


def _kernels(v, a, name):
    pairs = [(o, c) for o in range(a.shape[0]) for c in range(a.shape[1])][:KERNELS]
    return [p for o, c in pairs for p in v.auto(a[o, c], f"{name}[{o}, {c}]")]


def _gradients(v, parts):
    dx, dw, db = parts
    return _maps(v, dx, "dx") + _kernels(v, dw, "dw") + [v.text(db, "db")]


def render(args, expected, got, v):
    """The layer and the gradient coming in, then the three gradients going out: of the batch
    only item 0, of the channels and kernels only the first few."""
    x, w, dy = args["x"], args["w"], args["dy"]
    layer = f"x {x.shape}\nw {w.shape}\ns = {args['s']}, p = {args['p']}\ndy {dy.shape}\nb = {v.as_text(args['b'])}"
    if x.shape[1] == 3 and x.min() >= 0 and x.max() <= 1 and x[0, 0].size > 100:  # a colour picture
        picture = [v.image(x[0].transpose(1, 2, 0), "x[0], channels as RGB", f"shape {x[0].shape}")]
    else:
        picture = _maps(v, x, "x")
    rows = [{"label": "Input", "panels": [v.text(layer, "layer")] + picture + _kernels(v, w, "w") + _maps(v, dy, "dy")}]
    want = _split(expected, args)
    if want is not None:
        rows.append({"label": "Expected", "panels": _gradients(v, want)})
    if got is not None:
        mine = _split(got, args)
        if mine is None:
            n = x.size + w.size + w.shape[0]
            rows.append({"label": "Yours", "panels": [v.text(f"a flat array of {n} numbers was expected, yours has shape {np.shape(got)}", "Yours")]})
        else:
            rows.append({"label": "Yours", "panels": _gradients(v, mine)})
            if want is not None:
                panels = []
                for c in range(min(SHOWN, x.shape[1])):
                    for p in v.diff(want[0][0, c], mine[0][0, c]):
                        panels.append({**p, "title": f"|dx − yours|[0, {c}]"})
                if panels:
                    rows.append({"label": "Difference", "panels": panels})
    return rows
