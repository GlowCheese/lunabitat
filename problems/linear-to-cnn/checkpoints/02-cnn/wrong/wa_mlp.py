import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


def solve(train_images, train_labels, test_images):
    # Hidden layers on the raw pixels: more capacity, but every weight is still tied to one pixel,
    # so a stroke learnt at one position says nothing about the same stroke anywhere else.
    torch.manual_seed(0)
    device = torch.device("cuda")
    x = torch.from_numpy(train_images).to(device).float().flatten(1) / 255
    y = torch.from_numpy(train_labels).to(device)
    x_test = torch.from_numpy(test_images).to(device).float().flatten(1) / 255
    mean, std = x.mean(), x.std()
    x, x_test = (x - mean) / std, (x_test - mean) / std
    model = nn.Sequential(nn.Linear(x.shape[1], 512), nn.ReLU(), nn.Linear(512, 256), nn.ReLU(), nn.Linear(256, 10)).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3)
    for epoch in range(60):
        order = torch.randperm(len(x), device=device)
        for s in range(0, len(x), 64):
            i = order[s:s + 64]
            loss = F.cross_entropy(model(x[i]), y[i])
            opt.zero_grad()
            loss.backward()
            opt.step()
    model.eval()
    with torch.no_grad():
        return model(x_test).argmax(dim=1).cpu().numpy()
