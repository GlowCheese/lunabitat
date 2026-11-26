import numpy as np


def ssd_map(image, template):
    H, W = image.shape
    h, w = template.shape
    s = np.zeros((H + 1, W + 1))
    s[1:, 1:] = (image * image).cumsum(0).cumsum(1)
    squares = s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w]
    spectrum = np.fft.rfft2(image) * np.conj(np.fft.rfft2(template, (H, W)))
    cross = np.fft.irfft2(spectrum, (H, W))[: H - h + 1, : W - w + 1]
    return squares - 2 * cross + (template * template).sum()


def render(args, expected, got, v):
    """The image with the window of the highest ZNCC (green), the one SSD would pick when it is
    another (red) and your best window when it is not the expected one (yellow)."""
    image, template = args["image"], args["template"]
    h, w = template.shape
    pic = v.rgb(image, scale=max(1, 320 // max(image.shape)))

    def box(y, x, color):
        v.draw_boxes(pic, [[x, y, x + w - 1, y + h - 1]], color, width=2, inclusive=True)

    title, caption = "image", None
    if expected.max() > 0:
        y, x = (int(k) for k in np.unravel_index(np.argmax(expected), expected.shape))
        sy, sx = (int(k) for k in np.unravel_index(np.argmin(ssd_map(image, template)), expected.shape))
        title = "image · green: highest ZNCC"
        caption = f"highest ZNCC {expected[y, x]:.3f} at (y, x) = ({y}, {x})"
        if (sy, sx) != (y, x):
            box(sy, sx, v.RED)
            title += " · red: smallest SSD"
            caption += f" · smallest SSD at ({sy}, {sx})"
        else:
            caption += ", where the SSD is smallest too"
        if got is not None and got.shape == expected.shape and np.isfinite(got).all():
            gy, gx = (int(k) for k in np.unravel_index(np.argmax(got), got.shape))
            if (gy, gx) != (y, x):
                box(gy, gx, v.YELLOW)
                title += " · yellow: your highest"
                caption += f" · your highest {got[gy, gx]:.3f} at ({gy}, {gx})"
        box(y, x, v.GREEN)
    scene = v.image(pic, title, caption)
    if image.size <= v.TEXT_MAX_ELEMENTS:
        scene["text"] = v.as_text(image)
    out = v.auto(expected, "Expected")
    if got is not None:
        out += v.auto(got, "Yours") + v.diff(expected, got)
    return [{"label": "Input", "panels": [scene] + v.auto(template, "template")}, {"label": "Output", "panels": out}]
