"""Pictures of tests for people (F-007 samples, F-008 sample results).

A rendering is a list of rows; a row is {"label": str | None, "panels": [panel, ...]} and a panel is
{"title": str, "image": uint8 array (H, W) or (H, W, 3) | None, "text": str | None, "caption": str | None}.

A panel may hold both an image and its numbers (small arrays). A problem may ship `visual.py`
with `render(args, expected, got, v) -> rows`, where `v` is this module (helpers below), `args`
includes the hidden ground truth (keys starting with "_") and `got` is None when drawing a sample
without a submission. Otherwise `default_render` draws every argument and the outputs side by
side; in problem.md, `tables: [name, …]` marks 2D arrays that are rows of numbers, not pixels,
and `label_maps: [name, …]` integer maps of labels or classes (one colour per value).

`write(rows, folder, prefix)` saves the images as PNG and returns the rows as JSON-ready
manifests with file names instead of arrays. Only numpy and the standard library are used.
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

import numpy as np

MAX_SIDE = 384
MAX_ELEMENTS = 50_000_000
TEXT_MAX_ELEMENTS = 100
BATCH_SHOWN = 4

GREEN = (40, 170, 70)
RED = (220, 40, 40)
BLUE = (40, 110, 230)
YELLOW = (240, 200, 0)


# ---------------------------------------------------------------- panels

def image(arr, title: str, caption: str | None = None) -> dict:
    return {"title": title, "image": as_image(arr), "text": None, "caption": caption}


def text(value, title: str, caption: str | None = None) -> dict:
    return {"title": title, "image": None, "text": as_text(value), "caption": caption}


def auto(value, title: str, table: bool = False, label_map: bool = False) -> list[dict]:
    """Panels for any value: text for scalars, vectors and tables (rows of numbers such as boxes or
    points); an image for 2D arrays and colour images, with the numbers below it when small.
    A `label_map` (integer labels or classes) is drawn with one colour per value."""
    if value is None:
        return []
    arr = np.asarray(value)
    if arr.dtype == object or arr.size > MAX_ELEMENTS:
        return [text(f"array of shape {arr.shape}", title)]
    if arr.ndim <= 1 or arr.size == 0 or (table and arr.ndim == 2):
        return [text(arr, title, caption=f"shape {arr.shape}" if arr.ndim == 2 else None)]
    if arr.ndim == 2 or (arr.ndim == 3 and arr.shape[-1] == 3):
        small = arr.size <= TEXT_MAX_ELEMENTS * (3 if arr.ndim == 3 else 1)
        pic = labels(arr) if label_map and arr.ndim == 2 else as_image(arr)
        return [{"title": title, "image": _shrink(pic), "text": as_text(arr) if small else None, "caption": _range(arr)}]
    if arr.ndim in (3, 4):  # a batch of images
        shown = arr[:BATCH_SHOWN]
        panels = [image(a, f"{title}[{k}]", caption=_range(a)) for k, a in enumerate(shown)]
        if len(arr) > BATCH_SHOWN:
            panels[-1]["caption"] = f"first {BATCH_SHOWN} of {len(arr)}"
        return panels
    return [text(f"array of shape {arr.shape}", title)]


def diff(expected, got) -> list[dict]:
    """A heat map of |expected − got| when both are images of the same shape."""
    if expected is None or got is None:
        return []
    e, g = np.asarray(expected), np.asarray(got)
    if e.shape != g.shape:
        return [text(f"expected shape {e.shape}, yours {g.shape}", "Difference")]
    if e.size <= TEXT_MAX_ELEMENTS or e.ndim not in (2, 3) or (e.ndim == 2 and min(e.shape) <= 8):
        return []
    try:
        d = np.abs(e.astype(np.float64) - g.astype(np.float64))
    except (TypeError, ValueError):
        return []
    if d.ndim == 3:
        d = d.max(axis=-1)
    d = np.nan_to_num(d, nan=np.inf)
    worst = float(d[np.isfinite(d)].max()) if np.isfinite(d).any() else 0.0
    shade = np.where(np.isfinite(d), d / worst if worst > 0 else 0.0, 1.0)
    return [{"title": "Difference", "image": heat(shade), "text": None, "caption": f"max |diff| = {worst:.3g}" if worst > 0 else "identical"}]


def default_render(args: dict, expected, got, tables=(), label_maps=()) -> list[dict]:
    """Every argument, then the expected output, yours and their difference. `tables` names the
    2D arrays (arguments, or "expected" for the output) that hold rows of numbers, not pixels;
    `label_maps` those that hold labels or classes."""
    inputs = [p for name, value in args.items() if not name.startswith("_") for p in auto(value, name, name in tables, name in label_maps)]
    outputs = auto(expected, "Expected", "expected" in tables, "expected" in label_maps)
    if got is not None:
        outputs += auto(got, "Yours", "expected" in tables, "expected" in label_maps) + diff(expected, got)
    return [{"label": "Input", "panels": inputs}, {"label": "Output", "panels": outputs}]


# ---------------------------------------------------------------- conversion

def as_text(value) -> str:
    arr = np.asarray(value)
    if arr.ndim == 0:
        v = arr.item()
        return f"{v:.6g}" if isinstance(v, float) else str(v)
    with np.printoptions(precision=4, suppress=True, threshold=200, edgeitems=4, linewidth=100):
        return np.array2string(arr)


def as_image(arr, shrink: bool = True) -> np.ndarray:
    """Any 2D array, or an (H, W, 3) colour image, as uint8 for display (shrunk to MAX_SIDE)."""
    a = np.asarray(arr)
    fit = _shrink if shrink else np.ascontiguousarray
    if a.ndim == 3 and a.shape[-1] == 3:
        if a.dtype == np.uint8:
            return fit(a)
        f = np.nan_to_num(a.astype(np.float64))
        f = f / 255.0 if f.max() > 1.0 else f
        return fit(np.clip(f * 255 + 0.5, 0, 255).astype(np.uint8))
    if a.ndim != 2:
        raise ValueError(f"cannot draw an array of shape {a.shape}")
    if a.dtype == bool:
        return fit(a.astype(np.uint8) * 255)
    if a.dtype == np.uint8:
        return fit(a)
    f = np.nan_to_num(a.astype(np.float64))
    lo, hi = float(f.min()), float(f.max())
    if lo >= 0 and hi <= 1 and hi >= 0.5:  # an image in [0, 1]; dimmer ones (kernels…) are stretched
        g = f
    else:
        g = (f - lo) / (hi - lo) if hi > lo else np.zeros_like(f)
    return fit(np.clip(g * 255 + 0.5, 0, 255).astype(np.uint8))


class Canvas(np.ndarray):
    """An rgb() image that remembers how much it was blown up; draw_* take input-pixel coordinates."""

    scale = 1


MIN_SIDE = 160  # tiny inputs are blown up to at least this, so marks drawn on them stay readable


def rgb(arr, scale: int | None = None) -> np.ndarray:
    """A copy of any drawable array as an (H, W, 3) uint8 canvas to draw on, blown up `scale` times
    (by default only when tiny)."""
    img = as_image(arr, shrink=False)
    img = np.repeat(img[..., None], 3, axis=2) if img.ndim == 2 else img.copy()
    k = scale or max(1, MIN_SIDE // max(img.shape[:2]))
    canvas = np.ascontiguousarray(img.repeat(k, 0).repeat(k, 1)).view(Canvas)
    canvas.scale = k
    return canvas


def _px(img, *coords):
    """Input-pixel coordinates (pixel centres at integers) to canvas coordinates."""
    k = getattr(img, "scale", 1)
    return [(c + 0.5) * k - 0.5 for c in coords]


def labels(a) -> np.ndarray:
    """Label image: 0 black, every other value its own colour."""
    k = np.asarray(a).astype(np.int64)
    golden = (k * 0.6180339887) % 1.0
    h = golden * 6
    i = np.floor(h).astype(int) % 6
    f = h - np.floor(h)
    v, s = 0.95, 0.7
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    r = np.choose(i, [v, q, p, p, t, v])
    g = np.choose(i, [t, v, v, q, p, p])
    b = np.choose(i, [p, p, t, v, v, q])
    out = (np.stack([r, g, b], -1) * 255).astype(np.uint8)
    out[k == 0] = 0
    return out


def heat(x) -> np.ndarray:
    """Values in [0, 1] as dark blue → yellow → white."""
    x = np.clip(np.asarray(x, dtype=np.float64), 0, 1)
    r = np.clip(3 * x, 0, 1)
    g = np.clip(3 * x - 1, 0, 1)
    b = np.clip(3 * x - 2, 0, 1) * 0.8 + 0.2 * (1 - x)
    return _shrink((np.stack([r, g, b], -1) * 255 + 0.5).astype(np.uint8))


def _shrink(img: np.ndarray) -> np.ndarray:
    step = int(np.ceil(max(img.shape[0], img.shape[1]) / MAX_SIDE))
    return np.ascontiguousarray(img[::step, ::step]) if step > 1 else np.ascontiguousarray(img)


def _range(a) -> str | None:
    a = np.asarray(a)
    if a.dtype == bool or a.dtype == np.uint8:
        return f"shape {a.shape}"
    f = a.astype(np.float64)
    return f"shape {a.shape}, values {np.nanmin(f):.3g} … {np.nanmax(f):.3g}"


# ---------------------------------------------------------------- drawing on an rgb() image

def _put(img, ys, xs, color):
    h, w = img.shape[:2]
    ys, xs = np.asarray(ys, int), np.asarray(xs, int)
    keep = (ys >= 0) & (ys < h) & (xs >= 0) & (xs < w)
    img[ys[keep], xs[keep]] = color


def draw_line(img, x0, y0, x1, y1, color, width: int = 1):
    if not np.isfinite([x0, y0, x1, y1]).all():
        return img
    x0, y0, x1, y1 = _px(img, x0, y0, x1, y1)
    return _line(img, x0, y0, x1, y1, color, width)


def _line(img, x0, y0, x1, y1, color, width):
    h, w = img.shape[:2]
    n = int(min(max(abs(x1 - x0), abs(y1 - y0)), 4 * (h + w))) + 1  # bounded even for wild coordinates
    xs = np.round(np.linspace(x0, x1, n)).astype(int)
    ys = np.round(np.linspace(y0, y1, n)).astype(int)
    r = width // 2
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            _put(img, ys + dy, xs + dx, color)
    return img


def draw_polyline(img, pts, color, closed: bool = False, width: int = 1):
    pts = np.asarray(pts, dtype=float)
    pairs = list(zip(pts[:-1], pts[1:])) + ([(pts[-1], pts[0])] if closed and len(pts) > 2 else [])
    for (x0, y0), (x1, y1) in pairs:
        draw_line(img, x0, y0, x1, y1, color, width)
    return img


def draw_boxes(img, boxes, color, width: int = 1, inclusive: bool = False):
    """Boxes as [x1, y1, x2, y2] rows; `inclusive` when x2, y2 are the last pixel inside the box."""
    k = getattr(img, "scale", 1)
    for x0, y0, x1, y1 in np.asarray(boxes, dtype=float).reshape(-1, 4):
        if not np.isfinite([x0, y0, x1, y1]).all():
            continue
        if inclusive:  # the outline goes around the pixels, not through their centres
            x0, y0, x1, y1 = x0 * k, y0 * k, (x1 + 1) * k - 1, (y1 + 1) * k - 1
        else:
            x0, y0, x1, y1 = _px(img, x0, y0, x1, y1)
        for a, b, c, d in [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]:
            _line(img, a, b, c, d, color, width)
    return img


def draw_points(img, pts, color, r: int = 3, cross: bool = False, width: int = 1):
    """Points as (x, y) rows: a ring, or a cross when `cross`; r and width in canvas pixels."""
    for x, y in np.asarray(pts, dtype=float).reshape(-1, 2):
        if not np.isfinite([x, y]).all():
            continue
        x, y = _px(img, x, y)
        if cross:
            _line(img, x - r, y - r, x + r, y + r, color, width)
            _line(img, x - r, y + r, x + r, y - r, color, width)
        else:
            t = np.linspace(0, 2 * np.pi, 8 * r + 8)
            for rr in range(r, r + width):
                _put(img, np.round(y + rr * np.sin(t)), np.round(x + rr * np.cos(t)), color)
    return img


# ---------------------------------------------------------------- rendering and files

def render(problem: dict, args: dict, expected, got) -> list[dict]:
    """The problem's own render() if it has one, else the default. Never raises."""
    problem_dir = Path(problem["dir"])
    try:
        custom = problem_dir / "visual.py"
        if custom.is_file():
            import importlib.util
            import sys

            spec = importlib.util.spec_from_file_location(f"visual_{problem_dir.name}", custom)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.render(args, expected, got, sys.modules[__name__])
        def names(key):
            value = problem.get(key) or []
            return [value] if isinstance(value, str) else value

        return default_render(args, expected, got, names("tables"), names("label_maps"))
    except Exception as e:  # noqa: BLE001  a drawing bug must never break judging
        return [{"label": None, "panels": [text(f"could not draw this test: {type(e).__name__}: {e}", "Note")]}]


def write(rows: list[dict], folder: Path, prefix: str) -> list[dict]:
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for r, row in enumerate(rows):
        panels = []
        for p, panel in enumerate(row["panels"]):
            entry = {"title": panel["title"], "caption": panel.get("caption")}
            if panel.get("image") is not None:
                name = f"{prefix}-{r}-{p}.png"
                img = panel["image"]
                (folder / name).write_bytes(png(img))
                entry.update(image=name, width=int(img.shape[1]), height=int(img.shape[0]))
            if panel.get("text") is not None or panel.get("image") is None:
                entry["text"] = panel.get("text") or ""
            panels.append(entry)
        out.append({"label": row.get("label"), "panels": panels})
    return out


def png(img: np.ndarray) -> bytes:
    img = np.ascontiguousarray(img, dtype=np.uint8)
    h, w = img.shape[:2]
    colour = 2 if img.ndim == 3 else 0
    raw = np.concatenate([np.zeros((h, 1), np.uint8), img.reshape(h, -1)], axis=1).tobytes()

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", w, h, 8, colour, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
