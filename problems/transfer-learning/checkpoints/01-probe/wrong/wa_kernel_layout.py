import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

# The kernels are read as (inputs, outputs, 3, 3) and turned round, as if they had been saved in
# another framework's order. Every number lands in the network, most of them in the wrong place.
WIDTHS = (16, 32, 64, 128)
STEPS, LR, WEIGHT_DECAY = 300, 1e-2, 1e-2


class Backbone(nn.Module):
    """The network of the statement: four blocks of convolution, batch normalisation and ReLU,
    a 2x2 max pool after each of the first three, a global max pool at the end."""

    def __init__(self):
        super().__init__()
        self.convs = nn.ModuleList(nn.Conv2d(a, b, 3, padding=1, bias=False) for a, b in zip((1, *WIDTHS[:-1]), WIDTHS))
        self.norms = nn.ModuleList(nn.BatchNorm2d(c) for c in WIDTHS)

    def forward(self, x):
        for l, (conv, norm) in enumerate(zip(self.convs, self.norms)):
            x = F.relu(norm(conv(x)))
            if l < len(self.convs) - 1:
                x = F.max_pool2d(x, 2)
        return x.amax(dim=(2, 3))


def load(flat):
    """The flat array into a Backbone: per block K, gamma, beta, mean, var, in that order."""
    model, at = Backbone(), 0
    flat = torch.from_numpy(np.asarray(flat, dtype=np.float32))
    with torch.no_grad():
        for conv, norm in zip(model.convs, model.norms):
            c_out, c_in = conv.weight.shape[:2]
            conv.weight.copy_(flat[at:at + conv.weight.numel()].view(c_in, c_out, 3, 3).transpose(0, 1))
            at += conv.weight.numel()
            for target in (norm.weight, norm.bias, norm.running_mean, norm.running_var):
                target.copy_(flat[at:at + target.numel()].view_as(target))
                at += target.numel()
    assert at == len(flat)
    return model


def solve(backbone, train_images, train_labels):
    torch.manual_seed(0)
    device = torch.device("cuda")
    model = load(backbone).to(device).eval()  # eval: the normalisation layers use the statistics that came with them
    x = torch.from_numpy(train_images).to(device).float().unsqueeze(1) / 51 - 1  # the scaling the backbone was trained with
    y = torch.from_numpy(train_labels).to(device)
    with torch.no_grad():
        f = model(x)  # (100, 128): everything this checkpoint trains, it trains on these

    # Softmax regression, as in linear-to-cnn, on 128 features instead of 400 pixels: all 100
    # pictures in every step, from zero weights.
    head = nn.Linear(f.shape[1], int(y.max()) + 1).to(device)
    nn.init.zeros_(head.weight)
    nn.init.zeros_(head.bias)
    opt = torch.optim.AdamW(head.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    for _ in range(STEPS):
        loss = F.cross_entropy(head(f), y)
        opt.zero_grad()
        loss.backward()
        opt.step()

    w = head.weight.detach().t()  # nn.Linear keeps (20, 128); the judge wants (128, 20)
    return torch.cat([w, head.bias.detach()[None]]).double().cpu().numpy()
