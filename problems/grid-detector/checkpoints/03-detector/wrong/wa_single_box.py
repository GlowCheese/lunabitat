# The reference of checkpoint 1, as it is: one class and one box per picture, whatever the
# picture holds. With several glyphs it can find one of them at best, and what it regresses
# is a box between them.
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

EPOCHS, BATCH, LR = 40, 64, 2e-3
SIZE, CLASSES = 96, 5
BOX_WEIGHT = 20.0  # the box loss is on fractions of the picture and tiny next to the class loss


def block(c_in, c_out):
    return [nn.Conv2d(c_in, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU()]


class Network(nn.Module):
    """One stack of convolutions, two endings.

    Which glyph it is does not depend on where it is: the class comes from a global max pool, as
    in `linear-to-cnn`. Where it is must not be pooled away: the box comes from the flattened
    6x6 map through linear layers, as the corners did in checkpoint 1 of `keypoint-heatmaps`."""

    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            *block(1, 32), nn.MaxPool2d(2),  # 96 -> 48
            *block(32, 64), nn.MaxPool2d(2),  # 48 -> 24
            *block(64, 128), nn.MaxPool2d(2),  # 24 -> 12
            *block(128, 128), nn.MaxPool2d(2),  # 12 -> 6
            *block(128, 128),
        )
        self.classes = nn.Linear(128, CLASSES)
        self.box = nn.Sequential(nn.Flatten(), nn.Linear(128 * 6 * 6, 256), nn.ReLU(), nn.Linear(256, 4))

    def forward(self, x):
        f = self.features(x)
        return self.classes(f.amax(dim=(2, 3))), self.box(f)


def solve(train_images, train_boxes, train_classes, train_image, test_images):
    torch.manual_seed(0)
    device = torch.device("cuda")
    # One box per picture is all this network has: it is taught the first glyph listed for each
    # picture, and the pictures without a glyph are left out.
    first = np.full(len(train_images), -1)
    first[train_image[::-1]] = np.arange(len(train_image))[::-1]
    has = np.flatnonzero(first >= 0)
    train_images, train_boxes, train_classes = train_images[has], train_boxes[first[has]], train_classes[first[has]]

    x = torch.from_numpy(train_images).to(device).float().unsqueeze(1)
    x_test = torch.from_numpy(test_images).to(device).float().unsqueeze(1)
    mean, std = x.mean(), x.std()
    x, x_test = (x - mean) / std, (x_test - mean) / std
    y = torch.from_numpy(train_classes).to(device)
    b = torch.from_numpy(train_boxes).to(device).float() / SIZE
    box = torch.stack([(b[:, 0] + b[:, 2]) / 2, (b[:, 1] + b[:, 3]) / 2, b[:, 2] - b[:, 0], b[:, 3] - b[:, 1]], dim=1)

    model = Network().to(device)
    steps = EPOCHS * ((len(x) + BATCH - 1) // BATCH)
    opt = torch.optim.AdamW(model.parameters(), lr=LR)
    schedule = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=LR, total_steps=steps)
    model.train()
    for epoch in range(EPOCHS):
        order = torch.randperm(len(x), device=device)
        for s in range(0, len(x), BATCH):
            k = order[s:s + BATCH]
            scores, out = model(x[k])
            loss = F.cross_entropy(scores, y[k]) + BOX_WEIGHT * F.smooth_l1_loss(out, box[k], beta=0.02)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            schedule.step()

    model.eval()
    with torch.no_grad():
        outs = [model(x_test[s:s + 200]) for s in range(0, len(x_test), 200)]
    p, cls = F.softmax(torch.cat([o[0] for o in outs]), dim=1).max(dim=1)
    out = torch.cat([o[1] for o in outs]) * SIZE
    cx, cy, w, h = out.unbind(dim=1)
    picture = torch.arange(len(x_test), device=device).float()
    # one detection per test picture: picture, class, score, x1, y1, x2, y2
    return torch.stack([picture, cls.float(), p, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], dim=1).cpu().numpy()
