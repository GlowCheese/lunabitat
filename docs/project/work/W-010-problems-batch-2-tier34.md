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

**Done**: `keypoint-heatmaps` composed (ref 97%/94% against 85% bars; GPU verify 13–20 min on a shared GPU), under review. `unet-segmentation` composing. Two Fable composers at once hit the 5-hour usage limit, so the next composer (`grid-detector`) starts when `unet-segmentation` is done.

**2026-12-08, later**: not started. The list was approved before the owner's new rule (ideas from a Fable agent, vetted, then the owner picks); ask the owner whether it stands or goes through the ideas step. The owner kept the list (2026-12-08): compose it as it is, starting when the batch-1 composers free their slots.
