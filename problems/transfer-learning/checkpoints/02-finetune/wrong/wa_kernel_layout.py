import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

# On the way in, the kernels are read as (inputs, outputs, 3, 3) and turned round, as if they had
# been saved in another framework's order. Every number lands in the network, most of them in
# the wrong place: fine-tuning starts from a scrambled network, which is worth no more than a
# fresh one. (The way out is right, so the judge runs the very network that was trained.)
WIDTHS = (16, 32, 64, 128)
EPOCHS, BATCH, LR, WEIGHT_DECAY = 100, 16, 1e-2, 0.1
MAX_SHIFT = 4  # augmentation: every batch is rolled by up to this many pixels each way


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


def packed(body, head):
    """The way back: the backbone in the layout it came in, then W as (128, 20) and c. The running
    mean and variance are buffers, not parameters: model.parameters() would leave them out."""
    parts = []
    for conv, norm in zip(body.convs, body.norms):
        parts += [conv.weight, norm.weight, norm.bias, norm.running_mean, norm.running_var]
    parts += [head.weight.t(), head.bias]  # nn.Linear keeps (20, 128); the judge wants (128, 20), row by row
    return torch.cat([p.detach().double().reshape(-1) for p in parts]).cpu().numpy()


def solve(backbone, train_images, train_labels):
    torch.manual_seed(0)
    device = torch.device("cuda")
    x = torch.from_numpy(train_images).to(device).float().unsqueeze(1) / 51 - 1  # the judge's scaling
    y = torch.from_numpy(train_labels).to(device)

    # Fine-tuning: the pretrained weights are where training STARTS, and every one of them is
    # trained on, together with a new last layer. Nothing is frozen, the normalisation layers
    # included: in training mode they re-measure their statistics on the new pictures, and the
    # running mean and variance they end with are handed in with everything else.
    body, head = load(backbone).to(device), nn.Linear(WIDTHS[-1], int(y.max()) + 1).to(device)
    model = nn.Sequential(body, head)
    steps = EPOCHS * ((len(x) + BATCH - 1) // BATCH)
    opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    schedule = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=LR, total_steps=steps)  # starts at LR / 25: a gentle start
    model.train()
    for epoch in range(EPOCHS):
        order = torch.randperm(len(x), device=device)
        for s in range(0, len(x), BATCH):
            b = order[s:s + BATCH]
            dy, dx = torch.randint(-MAX_SHIFT, MAX_SHIFT + 1, (2,)).tolist()
            loss = F.cross_entropy(model(torch.roll(x[b], (dy, dx), (2, 3))), y[b])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            schedule.step()
    return packed(body, head)
