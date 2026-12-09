import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

EPOCHS, BATCH, LR = 120, 64, 2e-3
MAX_SHIFT = 3  # every corner is at least this far inside the picture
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


def augmented(x, y):
    """Mirrored left to right and top to bottom, each half of the time (the corners are put back
    in order), then rolled by a few pixels. `y` is on the network's scale: the picture is [-1, 1)."""
    if torch.rand(()) < 0.5:
        x = x.flip(3)
        y = torch.stack([-y[..., 0], y[..., 1]], dim=2)[:, [1, 0, 3, 2]]
    if torch.rand(()) < 0.5:
        x = x.flip(2)
        y = torch.stack([y[..., 0], -y[..., 1]], dim=2)[:, [3, 2, 1, 0]]
    dy, dx = torch.randint(-MAX_SHIFT, MAX_SHIFT + 1, (2,)).tolist()
    return torch.roll(x, (dy, dx), (2, 3)), y + y.new_tensor([dx, dy]) / (SIZE / 2)


# Regression pushed: the reference of checkpoint 1, shown mirrored and shifted copies for twice
# as many epochs. Examples teach the linear layers what a convolutional output has for free, and
# they teach it slowly: in this time about one corner in seven comes within half a pixel, and
# with 300 epochs about half of them.
def solve(train_images, train_points, test_images):
    torch.manual_seed(0)
    device = torch.device("cuda")
    x = torch.from_numpy(train_images).to(device).float().unsqueeze(1)
    x_test = torch.from_numpy(test_images).to(device).float().unsqueeze(1)
    mean, std = x.mean(), x.std()
    x, x_test = (x - mean) / std, (x_test - mean) / std
    # Targets on a scale the network's outputs start out on: the picture spans about [-1, 1].
    centre, half = (SIZE - 1) / 2, SIZE / 2
    y = (torch.from_numpy(train_points).to(device).float() - centre) / half

    model = network().to(device)
    steps = EPOCHS * ((len(x) + BATCH - 1) // BATCH)
    opt = torch.optim.AdamW(model.parameters(), lr=LR)
    schedule = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=LR, total_steps=steps)
    model.train()
    for epoch in range(EPOCHS):
        order = torch.randperm(len(x), device=device)
        for s in range(0, len(x), BATCH):
            xb, yb = augmented(x[order[s:s + BATCH]], y[order[s:s + BATCH]])
            loss = F.smooth_l1_loss(model(xb).view(-1, 4, 2), yb, beta=0.02)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            schedule.step()

    model.eval()
    with torch.no_grad():
        pred = torch.cat([model(x_test[s:s + 250]) for s in range(0, len(x_test), 250)])
    return (pred.view(-1, 4, 2) * half + centre).cpu().numpy()
