"""Trains the backbone of this problem and writes backbone.npz. Not run by the judge.

    .cache/envs/<the torch environment>/bin/python problems/transfer-learning/pretrain.py

(`uv run judge/judge.py envs` builds the environments; the one with torch is the one whose
site-packages hold it.) It needs a GPU and takes about five minutes.

The source task: the 200 source runes of checkpoints/01-probe/gen.py, drawn in chalk as that file
draws them, 560 000 pictures (2800 of each rune), and a classifier with one output per rune. Only
the four blocks in front of that classifier are kept.

GPU training is not bit-for-bit repeatable, so a rebuilt backbone.npz differs a little from the
one shipped. After rebuilding: put the hash this script prints into BACKBONE_SHA256 of both
checkpoints' gen.py (that is what makes the judge build its cached tests again), then measure
both checkpoints again: the bars were set for the file that is checked in.
"""
import hashlib
import importlib.util
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PER_RUNE, CHUNKS = 2800, 14
EPOCHS, BATCH, LR, MAX_SHIFT = 40, 128, 3e-3, 4


def _gen():
    spec = importlib.util.spec_from_file_location("gen_source", HERE / "checkpoints" / "01-probe" / "gen.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _draw(seed_and_n):
    seed, n = seed_and_n
    g = _gen()
    return g.dataset(np.random.default_rng(seed), n, g.SOURCE)


def main():
    import torch
    import torch.nn as nn
    import torch.nn.functional as F

    g = _gen()
    n = PER_RUNE * g.N_SOURCE
    t = time.time()
    with Pool(CHUNKS) as pool:
        parts = pool.map(_draw, [(5000 + i, n // CHUNKS) for i in range(CHUNKS)])
    images, labels = np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])
    val_images, val_labels = _draw((99, 25 * g.N_SOURCE))
    print(f"{len(images)} source pictures of {g.N_SOURCE} runes drawn in {time.time() - t:.0f} s", flush=True)

    def block(c_in, c_out):
        return nn.Sequential(nn.Conv2d(c_in, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU())

    class Backbone(nn.Module):
        def __init__(self):
            super().__init__()
            self.blocks = nn.ModuleList(block(a, b) for a, b in zip((1, *g.WIDTHS[:-1]), g.WIDTHS))

        def forward(self, x):
            for l, b in enumerate(self.blocks):
                x = b(x)
                if l < len(self.blocks) - 1:
                    x = F.max_pool2d(x, 2)
            return x.amax(dim=(2, 3))

    torch.manual_seed(0)
    device = torch.device("cuda")
    backbone = Backbone().to(device)
    model = nn.Sequential(backbone, nn.Linear(g.WIDTHS[-1], g.N_SOURCE)).to(device)
    x = torch.from_numpy(images).to(device).float().unsqueeze(1) / 51 - 1  # the scaling the statement gives
    y = torch.from_numpy(labels).to(device)
    steps = EPOCHS * ((len(x) + BATCH - 1) // BATCH)
    opt = torch.optim.AdamW(model.parameters(), lr=LR)
    schedule = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=LR, total_steps=steps)
    t = time.time()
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
    model.eval()
    xv = torch.from_numpy(val_images).to(device).float().unsqueeze(1) / 51 - 1
    with torch.no_grad():
        pred = torch.cat([model(xv[s:s + 1000]).argmax(1) for s in range(0, len(xv), 1000)]).cpu().numpy()
    accuracy = float((pred == val_labels).mean())
    print(f"trained in {time.time() - t:.0f} s; {accuracy:.2%} of {len(val_labels)} fresh source pictures right", flush=True)

    # The layout the statement gives: per block K (as conv.weight), gamma, beta, running mean, running variance.
    parts = []
    for b in backbone.blocks:
        conv, norm = b[0], b[1]
        parts += [conv.weight.flatten(), norm.weight, norm.bias, norm.running_mean, norm.running_var]
    flat = torch.cat([p.detach().float() for p in parts]).cpu().numpy()
    assert np.isfinite(flat).all()
    out = HERE / "backbone.npz"
    np.savez(out, backbone=flat, source_accuracy=np.float32(accuracy))
    print(f"{out.name}: {flat.size} numbers, {out.stat().st_size} bytes")
    print(f'BACKBONE_SHA256 = "{hashlib.sha256(out.read_bytes()).hexdigest()[:16]}"')


if __name__ == "__main__":
    main()
