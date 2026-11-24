import numpy as np

SHOWN = 6


def render(args, expected, got, v):
    """Each image with the true dot (green ring) and yours (red cross)."""
    truth = args["_centers"]
    rows = []
    for k, img in enumerate(args["images"][:SHOWN]):
        pic = v.rgb(img, scale=2)
        v.draw_points(pic, truth[k : k + 1], v.GREEN, r=14, width=2)
        caption = f"true dot ({truth[k][0]:.1f}, {truth[k][1]:.1f})"
        if got is not None and got.shape == truth.shape:
            v.draw_points(pic, got[k : k + 1], v.RED, r=8, cross=True, width=2)
            err = float(np.hypot(*(got[k] - truth[k])))
            caption += f" · yours ({got[k][0]:.1f}, {got[k][1]:.1f}), {err:.2f} px off ({'ok' if err <= 2 else 'too far'})"
        rows.append({"label": f"Image {k}", "panels": [v.image(pic, "green: true dot · red: yours", caption)]})
    if got is not None and got.shape != truth.shape:
        rows.append({"label": None, "panels": [v.text(got, "Yours", f"expected shape {truth.shape}")]})
    return rows
