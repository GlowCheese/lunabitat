---
id: I-005
kind: idea
title: Distractor quads in keypoint-heatmaps, so a hand-made pipeline no longer passes
summary: keypoint-heatmaps checkpoint 2 can be passed by thresholding and corner fitting; adding look-alike quads that are not the target would make the network's job the only route, at the cost of re-measuring every bar.
level: tech
status: new
area: problems
links: [M-007]
updated: 2026-12-09
---

The review of `keypoint-heatmaps` (W-010, 2026-12-08) found that a DeepPose-style cascade and a hand-made pipeline (threshold, contour, corner fit) also pass checkpoint 2; the texts say so. Scenes with a few distractor quads (same strokes, other shapes or sizes, partly hidden) would leave the learnt heatmap as the only reliable way to pick the right quad's corners. It changes `gen.py` of both checkpoints, so every bar, time budget and after-page number has to be measured again over 3 seeds. Worth doing only if the owner finds the problem too easy to game.
