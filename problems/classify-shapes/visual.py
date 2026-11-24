NAMES = ["circle", "square", "triangle"]
SHOWN = 8


def render(args, expected, got, v):
    """Each mask with its class and yours."""
    truth = args["_classes"]
    panels = []
    for k, m in enumerate(args["masks"][:SHOWN]):
        caption = NAMES[truth[k]]
        if got is not None and k < len(got):
            g = int(got[k])
            caption += f" · yours: {NAMES[g] if 0 <= g < 3 else g}" + (" ✓" if g == truth[k] else " ✗")
        panels.append(v.image(m, f"Image {k}", caption))
    return [{"label": None, "panels": panels}]
