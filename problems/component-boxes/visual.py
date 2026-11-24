def render(args, expected, got, v):
    """The labels with the true boxes (green) and yours (red)."""
    labels = args["labels"]

    def boxes_on(boxes, color):
        return v.draw_boxes(v.rgb(v.labels(labels)), boxes, color, width=2, inclusive=True)

    rows = [{"label": "Input", "panels": [v.image(v.labels(labels), "labels", f"shape {labels.shape}, {labels.max()} labels")]}]
    out = [v.image(boxes_on(expected, v.GREEN), "Expected boxes"), v.text(expected, "Expected")]
    if got is not None:
        if got.ndim == 2 and got.shape[-1] == 4:
            out.append(v.image(boxes_on(got, v.RED), "Your boxes"))
        out.append(v.text(got, "Yours"))
    rows.append({"label": "Output", "panels": out})
    return rows
