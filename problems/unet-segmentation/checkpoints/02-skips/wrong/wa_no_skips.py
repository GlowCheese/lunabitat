import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

CLASSES = 6
WIDTH, EPOCHS, BATCH, LR = 32, 60, 32, 2e-3


def block(c_in, c_out):
    """Two 3x3 convolutions, each with batch normalisation and ReLU. The map keeps its size."""
    return nn.Sequential(
        nn.Conv2d(c_in, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU(),
        nn.Conv2d(c_out, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU(),
    )


class EncoderDecoder(nn.Module):
    """The reference of checkpoint 1 with six outputs instead of four, and nothing else changed:
    the decoder has to redraw wires and specks one pixel wide from an 8x8 grid."""

    def __init__(self, classes, w=WIDTH):
        super().__init__()
        self.down1, self.down2, self.down3 = block(1, w), block(w, 2 * w), block(2 * w, 4 * w)  # at 64, 32, 16
        self.bottom = block(4 * w, 8 * w)  # at 8
        self.up3, self.up2, self.up1 = block(8 * w, 4 * w), block(4 * w, 2 * w), block(2 * w, w)  # at 16, 32, 64
        self.head = nn.Conv2d(w, classes, 1)  # a linear classifier at every pixel

    def forward(self, x):
        x = self.down1(x)
        x = self.down2(F.max_pool2d(x, 2))
        x = self.down3(F.max_pool2d(x, 2))
        x = self.bottom(F.max_pool2d(x, 2))
        x = self.up3(F.interpolate(x, scale_factor=2))  # nearest neighbour: every cell becomes 2x2
        x = self.up2(F.interpolate(x, scale_factor=2))
        x = self.up1(F.interpolate(x, scale_factor=2))
        return self.head(x)


def augment(x, y):
    """Mirror or transpose the batch: a disc stays a disc. The mask has to make the same move."""
    r = torch.randint(0, 8, (1,)).item()
    if r & 1:
        x, y = x.flip(-1), y.flip(-1)
    if r & 2:
        x, y = x.flip(-2), y.flip(-2)
    if r & 4:
        x, y = x.transpose(-1, -2), y.transpose(-1, -2)
    return x, y


def solve(train_images, train_masks, test_images):
    torch.manual_seed(0)
    device = torch.device("cuda")
    x = torch.from_numpy(train_images).to(device).float().unsqueeze(1)
    y = torch.from_numpy(train_masks).to(device).long()
    x_test = torch.from_numpy(test_images).to(device).float().unsqueeze(1)
    mean, std = x.mean(), x.std()
    x, x_test = (x - mean) / std, (x_test - mean) / std

    model = EncoderDecoder(CLASSES).to(device)
    steps = EPOCHS * (len(x) // BATCH)
    opt = torch.optim.AdamW(model.parameters(), lr=LR)
    schedule = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=LR, total_steps=steps)
    model.train()
    for epoch in range(EPOCHS):
        order = torch.randperm(len(x), device=device)
        for s in range(0, len(x) - BATCH + 1, BATCH):
            b = order[s:s + BATCH]
            xb, yb = augment(x[b], y[b])
            loss = F.cross_entropy(model(xb), yb)  # scores (B, K, H, W) against class ids (B, H, W): the mean over all pixels
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            schedule.step()

    model.eval()
    with torch.no_grad():
        pred = torch.cat([model(x_test[s:s + 100]).argmax(dim=1) for s in range(0, len(x_test), 100)])
    return pred.cpu().numpy().astype(np.uint8)
