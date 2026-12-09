---
id: W-010
kind: work
title: Problem batch 2 (tiers 3–4 for v2)
summary: Five training problems that each show why a modern design exists (skip connections, heatmaps, one-stage detection, normalisation, transfer), written once batch 1 is done.
level: tech
status: active
links: [v2, D-011, D-014, M-007, W-005]
updated: 2026-12-08
---

**Goal**: v2 needs tier 3–4 problems (owner, 2026-11-27). Each is multi-step (D-014). The first checkpoint is the naive design, which fails the bar. The next checkpoint is the design papers use, which passes. The debrief says why. GPU checkpoints run on the desktop.

**List** (approved by the owner 2026-12-08; slug, rating, topic skills):
- `unet-segmentation` 1700: encoder-decoder, segmentation-metrics. An FCN without skips blurs boundaries under the IoU bar; skip connections pass.
- `keypoint-heatmaps` 1700: keypoint-heatmaps. Regressing coordinates directly misses the pixel bar; heatmaps with a soft-argmax pass.
- `grid-detector` 1800: detection-head, box-encoding, average-precision, nms. A one-stage detector on glyph scenes, scored by AP (reuses `average-precision`).
- `batchnorm-deep-net` 1600: normalization-layers, training-loop. Batch norm forward/backward in numpy, then a deep plain net that only trains with it.
- `transfer-learning` 1700: transfer-learning, generalization. A provided backbone (weights as a file), a small target set; fine-tuning beats training from scratch.

**Not yet**: tier 4 needs the owner's photos (F-004); `deploy` topics (quantisation, latency on the Pi) come after.

**Steps**: these come before W-009's last tier-1 problem (`kmeans-colors`): v2 first. Start a composer whenever a slot frees (at most 3 agents, reviewers included); review one at a time; quiet verify with `LUNABITAT_WORKER_CAPS=gpu`; `web/scripts/e2e-attempt.mjs` style check through the dev web; commit; PR.

**State (2026-12-09)**: all five problems and W-009's `kmeans-colors` are reviewed, committed, verified (GPU caps) and walked through the dev web (`e2e-problems.mjs`, `e2e-attempt-refs.mjs`); merged in PR #27 (2026-12-09). Main's CI then failed on two wrong solutions that passed on the CI runner (`kmeans-colors`' MLE one-liner, which numpy squared in place, and `distance-transform`'s column scan, 6 to 20 times slower than the reference depending on the machine); fixed on `claude/fix-ci-wrong-solutions`, so the deploy waits for that PR.

**Left**: once deployed, time on the Pi a loop-over-centres solution of `kmeans-colors` against its limit, and the first sample draw of `transfer-learning` (its gen.py runs the backbone in numpy). Then this item is done.

**Done**:
- `keypoint-heatmaps` reviewed, fixed and committed (a DeepPose cascade and a hand-made pipeline also pass; the texts say so; making the hand-made route fail would need distractor quads, left for later).
- `unet-segmentation` reviewed, fixed and committed (a dilated net without pooling, and a wide two-pool net, also pass checkpoint 2; the texts say so; title no longer names U-Net).
- `grid-detector` reviewed, fixed and committed (3 checkpoints: one box on the GPU, decoding raw grid output in numpy, training the grid detector; mean mAP@0.5/0.75 ≥ 0.85). A box from the global pool also passes checkpoint 1, and a hand-made blob pipeline passes checkpoint 3; the texts say so. Title is now "Boxes Around Glyphs".
- `verify` now rejects a `def solve(` signature wrapped over lines (the web reads one line); it caught `average-precision` too. Main (with LaTeX and credits) is merged into the branch; the five problems written before LaTeX are converted (6da664e, ab18809, bd6b9eb).
- `batchnorm-deep-net` composed (numpy BN forward/backward; a fixed 20-layer plain net handed in as weights, BN folded into scale and shift, 97%). "No normalisation fails" does not hold: He init, an identity start and a padded shallow net also pass; the texts say so. Reviewed, fixed and committed (run counts softened: they move by one or two per batch of nine runs).
- `transfer-learning` reviewed twice, fixed and committed (a 392 KB pretrained backbone shipped as `backbone.npz`; checkpoint 1 a linear probe handed in as a layer, 93%; checkpoint 2 fine-tuning on runes drawn with a hollow pen, handed in as the whole network so the test pictures stay hidden, 87%). Frozen convolutions stay under the bar; tuned scratch training passes too, and the texts say so. Its web walk passed once the Pi was back on the LAN (2026-12-09).
- W-009's `kmeans-colors` reviewed, fixed and committed (test 14 resized so the memory limit falls between five and six live (N, K) arrays; a float32 wrong solution; the Note warns that a column-per-centre loop is near the time limit). Not yet timed on the Pi, where a loop over centres may lose more than the reference.
- Found while composing: a prepare killed halfway left a cache folder that broke the problem ('File exists'); fixed in PR #26 (merged).
