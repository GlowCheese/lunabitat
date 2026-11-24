SHOWN = 6


def render(args, expected, got, v):
    """Each image with the true count and yours."""
    truth = args["_counts"]
    panels = []
    for k, img in enumerate(args["images"][:SHOWN]):
        caption = f"{truth[k]} coins"
        if got is not None and k < len(got):
            caption += f" · you counted {got[k]}" + (" ✓" if got[k] == truth[k] else " ✗")
        panels.append(v.image(img, f"Image {k}", caption))
    return [{"label": None, "panels": panels}]
