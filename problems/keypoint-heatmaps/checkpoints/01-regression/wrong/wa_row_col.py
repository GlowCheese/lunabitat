import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

EPOCHS, BATCH, LR = 60, 64, 2e-3
SIZE = 96


def block(c_in, c_out):
    return [nn.Conv2d(c_in, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU()]


def network():
    return nn.Sequential(
        *block(1, 32), nn.MaxPool2d(2),  # 96 -> 48
        *block(32, 64), nn.MaxPool2d(2),  # 48 -> 24
        *block(64, 128), nn.MaxPool2d(2),  # 24 -> 12
        *block(128, 128), *block(128, 128),
        # Flattened, not pooled: every cell of the 12x12 map keeps weights of its own in the
        # linear layer that follows.
        nn.Flatten(), nn.Linear(128 * 12 * 12, 256), nn.ReLU(),
        nn.Linear(256, 8),  # x and y of the four corners
    )


def solve(train_images, train_points, test_images):
    torch.manual_seed(0)
    device = torch.device("cuda")
    x = torch.from_numpy(train_images).to(device).float().unsqueeze(1)
    x_test = torch.from_numpy(test_images).to(device).float().unsqueeze(1)
    mean, std = x.mean(), x.std()
    x, x_test = (x - mean) / std, (x_test - mean) / std
    centre, half = (SIZE - 1) / 2, SIZE / 2
    y = (torch.from_numpy(train_points).to(device).float() - centre) / half
    # The mistake: "an image is indexed [row, column], so a point is (row, column)". The network
    # learns the corners in that order without complaint, and they are handed back in it:
    # every corner comes out mirrored in the diagonal of the picture.
    y = y.flip(-1)

    model = network().to(device)
    steps = EPOCHS * ((len(x) + BATCH - 1) // BATCH)
    opt = torch.optim.AdamW(model.parameters(), lr=LR)
    schedule = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=LR, total_steps=steps)
    model.train()
    for epoch in range(EPOCHS):
        order = torch.randperm(len(x), device=device)
        for s in range(0, len(x), BATCH):
            b = order[s:s + BATCH]
            # Smooth L1: a square near zero (below beta, 0.96 px here), a straight line beyond,
            # so a few bad misses do not swamp the many small ones.
            loss = F.smooth_l1_loss(model(x[b]).view(-1, 4, 2), y[b], beta=0.02)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            schedule.step()

    model.eval()
    with torch.no_grad():
        pred = torch.cat([model(x_test[s:s + 250]) for s in range(0, len(x_test), 250)])
    return (pred.view(-1, 4, 2) * half + centre).cpu().numpy()
