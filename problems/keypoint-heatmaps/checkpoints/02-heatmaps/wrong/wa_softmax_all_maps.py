import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

EPOCHS, BATCH, LR = 40, 64, 2e-3
SIZE = 96
STRIDE = 2  # one cell of a heatmap covers STRIDE x STRIDE pixels of the picture


def block(c_in, c_out):
    return nn.Sequential(nn.Conv2d(c_in, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU())


class Network(nn.Module):
    """Convolutions from the picture to four heatmaps: no flatten, no linear layer.

    On the way down the maps get coarser and every cell sees more of the picture: enough to tell
    the card from a pen, and its top-left corner from its top-right. On the way up each map is
    joined with the map of its own size from the way down, which still has the edges where they
    are. The heatmaps come out at half the picture's resolution, one per corner."""

    def __init__(self):
        super().__init__()
        self.down1 = block(1, 32)  # 96 x 96
        self.down2 = block(32, 64)  # 48 x 48
        self.down3 = block(64, 128)  # 24 x 24
        self.bottom = nn.Sequential(block(128, 128), block(128, 128))  # 12 x 12
        self.up3 = block(128 + 128, 128)  # 24 x 24
        self.up2 = block(128 + 64, 64)  # 48 x 48
        self.head = nn.Conv2d(64, 4, 1)

    def forward(self, x):
        a = self.down1(x)
        b = self.down2(F.max_pool2d(a, 2))
        c = self.down3(F.max_pool2d(b, 2))
        d = self.bottom(F.max_pool2d(c, 2))
        c = self.up3(torch.cat([F.interpolate(d, scale_factor=2), c], dim=1))
        b = self.up2(torch.cat([F.interpolate(c, scale_factor=2), b], dim=1))
        return self.head(b)


def soft_argmax(heatmaps):
    """(B, K, H, W) heatmaps to (B, K, 2) points (x, y) in the picture's pixels."""
    b, k, h, w = heatmaps.shape
    # The mistake: flatten(1) instead of flatten(2). The softmax runs over the cells of all four
    # maps together, so the four maps share one unit of probability instead of having one each.
    # Nothing fails; every expected position is scaled by its map's share, about a quarter, and
    # no heatmap can make up for that: a corner far from the top-left of the picture is out of reach.
    p = F.softmax(heatmaps.flatten(1), dim=1).view(b, k, h, w)
    cols = torch.arange(w, device=p.device, dtype=p.dtype)
    rows = torch.arange(h, device=p.device, dtype=p.dtype)
    x = (p.sum(dim=2) * cols).sum(dim=2)  # the expected column
    y = (p.sum(dim=3) * rows).sum(dim=2)  # the expected row
    # cell j covers the pixels STRIDE * j ... STRIDE * j + STRIDE - 1: its centre is half a cell in
    return torch.stack([x, y], dim=2) * STRIDE + (STRIDE - 1) / 2


def mirrored(x, y):
    """A batch and its corners, flipped left to right and top to bottom, each half of the time.
    A mirrored card is still a card, but its top-left corner is now its top-right one: the
    coordinates are mirrored and the corners are put back in order."""
    if torch.rand(()) < 0.5:
        x = x.flip(3)
        y = torch.stack([SIZE - 1 - y[..., 0], y[..., 1]], dim=2)[:, [1, 0, 3, 2]]
    if torch.rand(()) < 0.5:
        x = x.flip(2)
        y = torch.stack([y[..., 0], SIZE - 1 - y[..., 1]], dim=2)[:, [3, 2, 1, 0]]
    return x, y


def solve(train_images, train_points, test_images):
    torch.manual_seed(0)
    device = torch.device("cuda")
    x = torch.from_numpy(train_images).to(device).float().unsqueeze(1)
    y = torch.from_numpy(train_points).to(device).float()
    x_test = torch.from_numpy(test_images).to(device).float().unsqueeze(1)
    mean, std = x.mean(), x.std()
    x, x_test = (x - mean) / std, (x_test - mean) / std

    model = Network().to(device)
    steps = EPOCHS * ((len(x) + BATCH - 1) // BATCH)
    opt = torch.optim.AdamW(model.parameters(), lr=LR)
    schedule = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=LR, total_steps=steps)
    model.train()
    for epoch in range(EPOCHS):
        order = torch.randperm(len(x), device=device)
        for s in range(0, len(x), BATCH):
            xb, yb = mirrored(x[order[s:s + BATCH]], y[order[s:s + BATCH]])
            # The soft-argmax is differentiable, so the loss is on the coordinates themselves, in
            # pixels: nobody has to say what a good heatmap looks like.
            loss = F.l1_loss(soft_argmax(model(xb)), yb)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            schedule.step()

    model.eval()
    with torch.no_grad():
        pred = torch.cat([soft_argmax(model(x_test[s:s + 250])) for s in range(0, len(x_test), 250)])
    return pred.cpu().numpy()
