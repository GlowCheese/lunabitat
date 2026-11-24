import numpy as np


def _canvas(boxes):
    hi = np.ceil(boxes[:, 2:].max(0) + 5).astype(int)
    scale = max(1.0, 240 / hi.max())
    return np.full((int(hi[1] * scale), int(hi[0] * scale), 3), 255, np.uint8), scale


def render(args, expected, got, v):
    """All boxes in grey; kept boxes in green (expected) and red (yours)."""
    boxes = np.asarray(args["boxes"], float)

    def picture(keep, color):
        pic, s = _canvas(boxes)
        v.draw_boxes(pic, boxes * s, (200, 200, 200))
        if keep is not None and np.size(keep):
            idx = np.asarray(keep, int).ravel()
            idx = idx[(idx >= 0) & (idx < len(boxes))]
            v.draw_boxes(pic, boxes[idx] * s, color, width=2)
        return pic

    inputs = [v.image(picture(None, None), "boxes", f"{len(boxes)} boxes, threshold {args['iou_threshold']}"), v.text(args["scores"], "scores")]
    outputs = [v.image(picture(expected, v.GREEN), "Expected kept"), v.text(expected, "Expected")]
    if got is not None:
        outputs += [v.image(picture(got, v.RED), "Your kept"), v.text(got, "Yours")]
    return [{"label": "Input", "panels": inputs}, {"label": "Output", "panels": outputs}]
