# A grid head whose cells regress the centre in picture coordinates (a fraction of the whole
# picture) instead of an offset inside the cell. A convolution answers the same way wherever
# its cell is, so it cannot know the number it is asked for.
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

EPOCHS, BATCH, LR = 30, 64, 2e-3
SIZE, STRIDE, ANCHOR, CLASSES = 96, 8, 24.0, 5
GRID = SIZE // STRIDE
KEEP, NMS_IOU = 0.01, 0.5  # the score below which a cell is dropped (low: AP ranks the detections itself), and the overlap above which NMS removes a box


def block(c_in, c_out):
    return [nn.Conv2d(c_in, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU()]


def network():
    """Convolutions from the picture to a 12x12 map with 5 + CLASSES numbers in every cell:
    t_o, t_x, t_y, t_w, t_h and the class scores. No flatten, no linear layer: the head is a 1x1
    convolution, the same weights in every cell."""
    head = nn.Conv2d(128, 5 + CLASSES, 1)
    nn.init.constant_(head.bias[:1], -4.0)  # every cell starts out saying "nothing here", which is nearly always true
    return nn.Sequential(
        *block(1, 32), nn.MaxPool2d(2),  # 96 -> 48
        *block(32, 64), nn.MaxPool2d(2),  # 48 -> 24
        *block(64, 128), nn.MaxPool2d(2),  # 24 -> 12
        *block(128, 128), *block(128, 128),  # a cell now sees 54 pixels: more than the largest glyph
        head,
    )


def targets(boxes, classes, image, n, device):
    """What every cell should say. The cell that holds a glyph's centre is responsible for it:
    objectness 1, the centre as a fraction of the cell, the size as a log ratio to the anchor,
    and the class. All other cells: objectness 0, and nothing is asked of their other outputs."""
    cx, cy = (boxes[:, 0] + boxes[:, 2]) / 2, (boxes[:, 1] + boxes[:, 3]) / 2
    w, h = boxes[:, 2] - boxes[:, 0], boxes[:, 3] - boxes[:, 1]
    j, i = np.floor(cx / STRIDE).astype(np.int64), np.floor(cy / STRIDE).astype(np.int64)  # column from x, row from y
    obj = np.zeros((n, GRID, GRID), np.float32)
    box = np.zeros((n, 4, GRID, GRID), np.float32)
    cls = np.zeros((n, GRID, GRID), np.int64)
    obj[image, i, j] = 1
    box[image, 0, i, j] = cx / SIZE  # where in the picture, not where in the cell
    box[image, 1, i, j] = cy / SIZE
    box[image, 2, i, j] = np.log(w / ANCHOR)
    box[image, 3, i, j] = np.log(h / ANCHOR)
    cls[image, i, j] = classes
    return [torch.from_numpy(a).to(device) for a in (obj, box, cls)]


def loss_of(out, obj, box, cls):
    responsible = obj > 0
    n = responsible.sum().clamp(min=1)
    # Objectness is asked of every cell, about 140 empty ones for every 3 with a glyph. The sum is
    # divided by the number of glyphs, not of cells, so the few cells that matter are not averaged away.
    loss = F.binary_cross_entropy_with_logits(out[:, 0], obj, reduction="sum") / n
    o = out.permute(0, 2, 3, 1)[responsible]  # (glyphs in the batch, 5 + CLASSES)
    t = box.permute(0, 2, 3, 1)[responsible]
    loss = loss + F.binary_cross_entropy_with_logits(o[:, 1:3], t[:, :2], reduction="sum") / n  # sigmoid(t_x), sigmoid(t_y) against the fractions
    loss = loss + 2 * F.smooth_l1_loss(o[:, 3:5], t[:, 2:], beta=0.1, reduction="sum") / n  # the log sizes
    return loss + F.cross_entropy(o[:, 5:], cls[responsible], reduction="sum") / n


def decode(out):
    """Raw output (B, 5 + CLASSES, S, S) to a score, a class and a box (x1, y1, x2, y2) per cell."""
    s = out.shape[-1]
    col = torch.arange(s, device=out.device).view(1, 1, s)
    row = torch.arange(s, device=out.device).view(1, s, 1)
    cx = SIZE * torch.sigmoid(out[:, 1]) + 0 * col
    cy = SIZE * torch.sigmoid(out[:, 2]) + 0 * row
    w, h = ANCHOR * torch.exp(out[:, 3]), ANCHOR * torch.exp(out[:, 4])
    p, cls = F.softmax(out[:, 5:], dim=1).max(dim=1)
    return torch.sigmoid(out[:, 0]) * p, cls, torch.stack([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], dim=-1)


def nms(boxes, scores, threshold):
    """Greedy non-maximum suppression, as in `nms`: the indices kept, best first."""
    order = np.argsort(-scores, kind="stable")
    keep = []
    while order.size:
        i = order[0]
        keep.append(i)
        rest = order[1:]
        b, o = boxes[i], boxes[rest]
        w = np.clip(np.minimum(b[2], o[:, 2]) - np.maximum(b[0], o[:, 0]), 0, None)
        h = np.clip(np.minimum(b[3], o[:, 3]) - np.maximum(b[1], o[:, 1]), 0, None)
        inter = w * h
        iou = inter / ((b[2] - b[0]) * (b[3] - b[1]) + (o[:, 2] - o[:, 0]) * (o[:, 3] - o[:, 1]) - inter)
        order = rest[iou <= threshold]
    return np.array(keep, dtype=np.int64)


def detections(score, cls, boxes):
    """Per picture: the cells over the cut-off, then NMS among the boxes of each class."""
    score, cls, boxes = score.cpu().numpy(), cls.cpu().numpy(), boxes.cpu().numpy()
    rows = []
    for k in range(len(score)):
        cells = score[k] >= KEEP
        sc, c, b = score[k][cells], cls[k][cells], boxes[k][cells]
        for one in np.unique(c):
            of = np.flatnonzero(c == one)
            kept = of[nms(b[of], sc[of], NMS_IOU)]
            rows.append(np.column_stack([np.full(len(kept), k), c[kept], sc[kept], b[kept]]))
    return np.concatenate(rows) if rows else np.zeros((0, 7))


def solve(train_images, train_boxes, train_classes, train_image, test_images):
    torch.manual_seed(0)
    device = torch.device("cuda")
    x = torch.from_numpy(train_images).to(device).float().unsqueeze(1)
    x_test = torch.from_numpy(test_images).to(device).float().unsqueeze(1)
    mean, std = x.mean(), x.std()
    x, x_test = (x - mean) / std, (x_test - mean) / std
    obj, box, cls = targets(train_boxes, train_classes, train_image, len(x), device)

    model = network().to(device)
    steps = EPOCHS * ((len(x) + BATCH - 1) // BATCH)
    opt = torch.optim.AdamW(model.parameters(), lr=LR)
    schedule = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=LR, total_steps=steps)
    model.train()
    for epoch in range(EPOCHS):
        order = torch.randperm(len(x), device=device)
        for s in range(0, len(x), BATCH):
            b = order[s:s + BATCH]
            loss = loss_of(model(x[b]), obj[b], box[b], cls[b])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            schedule.step()

    model.eval()
    with torch.no_grad():
        out = torch.cat([model(x_test[s:s + 200]) for s in range(0, len(x_test), 200)])
    return detections(*decode(out))
