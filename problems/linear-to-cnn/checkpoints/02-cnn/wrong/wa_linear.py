import numpy as np
import torch
import torch.nn.functional as F


def solve(train_images, train_labels, test_images):
    # Checkpoint 1 again: softmax regression on the raw pixels, one weight per pixel and class.
    # It fits the 250 training pictures and knows nothing about a glyph that sits anywhere else.
    torch.manual_seed(0)
    device = torch.device("cuda")
    x = torch.from_numpy(train_images).to(device).float().flatten(1) / 255
    y = torch.from_numpy(train_labels).to(device)
    x_test = torch.from_numpy(test_images).to(device).float().flatten(1) / 255
    w = torch.zeros(x.shape[1], 10, device=device, requires_grad=True)
    b = torch.zeros(10, device=device, requires_grad=True)
    opt = torch.optim.SGD([w, b], lr=0.5)
    for epoch in range(60):
        order = torch.randperm(len(x), device=device)
        for s in range(0, len(x), 100):
            i = order[s:s + 100]
            loss = F.cross_entropy(x[i] @ w + b, y[i])
            opt.zero_grad()
            loss.backward()
            opt.step()
    with torch.no_grad():
        return (x_test @ w + b).argmax(dim=1).cpu().numpy()
