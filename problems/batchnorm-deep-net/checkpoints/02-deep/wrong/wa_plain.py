import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

LAYERS, WIDTH, POOL_AFTER = 20, 16, (6, 13)
EPOCHS, BATCH, LR = 20, 64, 1e-2


class Network(nn.Module):
    """The judge's network exactly as it is drawn: convolution, ReLU, twenty times. No normalisation,
    PyTorch's own initial weights, and the reference's optimiser, learning rate and schedule. Every
    layer hands on about a third of the differences between pictures; after twenty there is nothing
    left to classify, and no gradient to say so. The loss stays at ln 10."""

    def __init__(self):
        super().__init__()
        self.convs = nn.ModuleList(nn.Conv2d(1 if l == 0 else WIDTH, WIDTH, 3, padding=1) for l in range(LAYERS))
        self.head = nn.Linear(WIDTH, 10)

    def forward(self, x):
        for l, conv in enumerate(self.convs):
            x = F.relu(conv(x))
            if l + 1 in POOL_AFTER:
                x = F.max_pool2d(x, 2)
        return self.head(x.amax(dim=(2, 3)))


def packed(model):
    """A plain network is already the judge's: the scale is 1 and the shift is the convolution's bias."""
    parts = []
    for conv in model.convs:
        parts += [conv.weight.flatten(), torch.ones(WIDTH, device=conv.weight.device), conv.bias]
    parts += [model.head.weight.t().flatten(), model.head.bias]  # nn.Linear keeps (10, 16); the judge wants (16, 10)
    return torch.cat([p.detach().double() for p in parts]).cpu().numpy()


def solve(train_images, train_labels):
    torch.manual_seed(0)
    device = torch.device("cuda")
    x = torch.from_numpy(train_images).to(device).float().unsqueeze(1) / 51 - 1  # the judge's scaling
    y = torch.from_numpy(train_labels).to(device)

    model = Network().to(device)
    steps = EPOCHS * (len(x) // BATCH)
    opt = torch.optim.AdamW(model.parameters(), lr=LR)
    schedule = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=LR, total_steps=steps)
    model.train()
    for epoch in range(EPOCHS):
        order = torch.randperm(len(x), device=device)
        for s in range(0, len(x) - BATCH + 1, BATCH):
            b = order[s:s + BATCH]
            loss = F.cross_entropy(model(x[b]), y[b])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            schedule.step()
    return packed(model)
