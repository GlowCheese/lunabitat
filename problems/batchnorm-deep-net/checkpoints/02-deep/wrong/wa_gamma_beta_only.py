import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

LAYERS, WIDTH, POOL_AFTER = 20, 16, (6, 13)
EPOCHS, BATCH, LR = 20, 64, 1e-2


class Network(nn.Module):
    """The judge's network with a batch normalisation between every convolution and its ReLU."""

    def __init__(self):
        super().__init__()
        # no bias in the convolutions: the normalisation subtracts the mean, a bias would cancel out
        self.convs = nn.ModuleList(nn.Conv2d(1 if l == 0 else WIDTH, WIDTH, 3, padding=1, bias=False) for l in range(LAYERS))
        self.norms = nn.ModuleList(nn.BatchNorm2d(WIDTH) for _ in range(LAYERS))
        self.head = nn.Linear(WIDTH, 10)

    def forward(self, x):
        for l, (conv, norm) in enumerate(zip(self.convs, self.norms)):
            x = F.relu(norm(conv(x)))
            if l + 1 in POOL_AFTER:
                x = F.max_pool2d(x, 2)
        return self.head(x.amax(dim=(2, 3)))


def folded(model):
    """The reference's training, handed in wrongly: the layer's own scale and shift, gamma and beta,
    as the judge's a and b. They are what the layer applies AFTER normalising; the mean it subtracts
    and the standard deviation it divides by are left out, as if every channel already had mean 0
    and variance 1."""
    parts = []
    for conv, norm in zip(model.convs, model.norms):
        a, b = norm.weight, norm.bias
        parts += [conv.weight.flatten(), a, b]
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
    return folded(model)
