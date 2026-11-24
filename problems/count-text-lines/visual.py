SHOWN = 4


def render(args, expected, got, v):
    """Each page with the true line count and yours."""
    truth = args["_counts"]
    panels = []
    for k, page in enumerate(args["pages"][:SHOWN]):
        caption = f"{truth[k]} lines"
        if got is not None and k < len(got):
            caption += f" · you counted {got[k]}" + (" ✓" if got[k] == truth[k] else " ✗")
        panels.append(v.image(page, f"Page {k}", caption))
    return [{"label": None, "panels": panels}]
