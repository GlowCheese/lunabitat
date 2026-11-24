import numpy as np

SHOWN = 4


def render(args, expected, got, v):
    """Each photo with the true sheet outline (green) and yours (red)."""
    truth = args["_corners"]
    rows = []
    for k, img in enumerate(args["images"][:SHOWN]):
        pic = v.rgb(img)
        v.draw_polyline(pic, truth[k], v.GREEN, closed=True, width=3)
        caption = "green: true corners TL, TR, BR, BL"
        if got is not None and got.shape == truth.shape:
            v.draw_polyline(pic, got[k], v.RED, closed=True)
            v.draw_points(pic, got[k][:1], v.RED, r=6, cross=True)
            err = float(np.sqrt(((got[k] - truth[k]) ** 2).sum(-1)).max())
            caption += f" · red: yours (cross on your TL), worst corner {err:.1f} px off"
        rows.append({"label": f"Image {k}", "panels": [v.image(pic, "Photo", caption)]})
    return rows
