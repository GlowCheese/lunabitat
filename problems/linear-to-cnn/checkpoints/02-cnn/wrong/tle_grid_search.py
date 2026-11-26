import itertools

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

# The reference's recipe, with model selection done inside solve: every combination of width,
# learning rate, batch size and number of epochs is trained on five folds, 360 trainings in all,
# before the final one. Each is quick; together they take minutes. The budget is per call:
# choosing hyperparameters belongs on your own machine, before you submit.
WIDTHS, RATES, BATCHES, EPOCHS, FOLDS = (16, 32, 64), (5e-4, 1e-3, 2e-3, 4e-3), (32, 64), (30, 60, 120), 5
MAX_SHIFT = 8


def block(c_in, c_out):
    return [nn.Conv2d(c_in, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU()]


def network(w):
    return nn.Sequential(
        *block(1, w), nn.MaxPool2d(2),
        *block(w, 2 * w), nn.MaxPool2d(2),
        *block(2 * w, 4 * w), nn.MaxPool2d(2),
        *block(4 * w, 4 * w),
        nn.AdaptiveMaxPool2d(1), nn.Flatten(),
        nn.Linear(4 * w, 10),
    )


def train(x, y, width, lr, batch, epochs):
    model = network(width).to(x.device)
    steps = epochs * ((len(x) + batch - 1) // batch)
    opt = torch.optim.AdamW(model.parameters(), lr=lr)
    schedule = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=steps)
    model.train()
    for epoch in range(epochs):
        order = torch.randperm(len(x), device=x.device)
        for s in range(0, len(x), batch):
            b = order[s:s + batch]
            dy, dx = torch.randint(-MAX_SHIFT, MAX_SHIFT + 1, (2,)).tolist()
            loss = F.cross_entropy(model(torch.roll(x[b], (dy, dx), (2, 3))), y[b])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            schedule.step()
    return model.eval()


def predict(model, x):
    with torch.no_grad():
        return torch.cat([model(x[s:s + 500]).argmax(dim=1) for s in range(0, len(x), 500)])


def solve(train_images, train_labels, test_images):
    torch.manual_seed(0)
    device = torch.device("cuda")
    x = torch.from_numpy(train_images).to(device).float().unsqueeze(1)
    y = torch.from_numpy(train_labels).to(device)
    x_test = torch.from_numpy(test_images).to(device).float().unsqueeze(1)
    mean, std = x.mean(), x.std()
    x, x_test = (x - mean) / std, (x_test - mean) / std

    fold = torch.arange(len(x), device=device) % FOLDS
    best, best_score = None, -1.0
    for choice in itertools.product(WIDTHS, RATES, BATCHES, EPOCHS):
        score = 0.0
        for k in range(FOLDS):
            model = train(x[fold != k], y[fold != k], *choice)
            score += (predict(model, x[fold == k]) == y[fold == k]).float().mean().item()
        if score > best_score:
            best, best_score = choice, score
    return predict(train(x, y, *best), x_test).cpu().numpy()
