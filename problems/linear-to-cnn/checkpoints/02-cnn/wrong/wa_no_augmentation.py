import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

# The reference, network and schedule, without its augmentation: the same 250 pictures in the
# same places every epoch. Training accuracy reaches 100% and the test pictures stay in the low 80s;
# stopping earlier does not close the gap, the pictures simply lack variety.
EPOCHS, BATCH, LR = 60, 64, 2e-3


def block(c_in, c_out):
    return [nn.Conv2d(c_in, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU()]


def network():
    return nn.Sequential(
        *block(1, 32), nn.MaxPool2d(2),  # 48 -> 24
        *block(32, 64), nn.MaxPool2d(2),  # 24 -> 12
        *block(64, 128), nn.MaxPool2d(2),  # 12 -> 6
        *block(128, 128),
        nn.AdaptiveMaxPool2d(1), nn.Flatten(),  # the strongest response of each feature, wherever it is
        nn.Linear(128, 10),
    )


def solve(train_images, train_labels, test_images):
    torch.manual_seed(0)
    device = torch.device("cuda")
    x = torch.from_numpy(train_images).to(device).float().unsqueeze(1)
    y = torch.from_numpy(train_labels).to(device)
    x_test = torch.from_numpy(test_images).to(device).float().unsqueeze(1)
    mean, std = x.mean(), x.std()
    x, x_test = (x - mean) / std, (x_test - mean) / std

    model = network().to(device)
    steps = EPOCHS * ((len(x) + BATCH - 1) // BATCH)
    opt = torch.optim.AdamW(model.parameters(), lr=LR)
    schedule = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=LR, total_steps=steps)
    model.train()
    for epoch in range(EPOCHS):
        order = torch.randperm(len(x), device=device)
        for s in range(0, len(x), BATCH):
            b = order[s:s + BATCH]
            loss = F.cross_entropy(model(x[b]), y[b])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            schedule.step()

    model.eval()
    with torch.no_grad():
        pred = torch.cat([model(x_test[s:s + 500]).argmax(dim=1) for s in range(0, len(x_test), 500)])
    return pred.cpu().numpy()
