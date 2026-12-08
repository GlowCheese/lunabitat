---
title: Hough Line Accumulator
tier: 1
rating: 1600
tags: [features, lines, voting]
skills: [hough-transform, scatter-add]
gist: Build the (rho, theta) Hough vote accumulator of an edge map.
composer: Opus 5.5
tolerance: 0
samples: [0, 3]
---
The **Hough transform** finds lines by voting. Every line can be written `ρ = x cos θ + y sin θ`; each edge pixel votes for all `(ρ, θ)` lines passing through it, and real lines show up as peaks in the vote table.

Build the vote table (the accumulator):

- `θ_j = j · π / n_theta` for `j = 0 … n_theta − 1`, computed as `np.arange(n_theta) * np.pi / n_theta`.
- `D = ceil(sqrt((H − 1)² + (W − 1)²))`, and there are `2D + 1` rho bins.
- Each edge pixel at column `x`, row `y` adds one vote to bin `[floor(ρ + 0.5) + D, j]` for every `j`, where `ρ = x * cos(θ_j) + y * sin(θ_j)` (computed in that order).

## Task

```python
def solve(edges: np.ndarray, n_theta: int) -> np.ndarray
```

- `edges` has shape `(H, W)`, dtype `bool`, `1 ≤ H, W ≤ 1024`, at most 50 000 edge pixels; `1 ≤ n_theta ≤ 360`.
- Return a `(2D + 1, n_theta)` integer array of vote counts.

## Example

```python
edges = np.zeros((3, 3), bool); edges[:, 1] = True     # vertical line x = 1
acc = solve(edges, 2)                                  # θ = 0 and θ = π/2; D = 3
acc[:, 0]   # column θ = 0: all 3 votes at ρ = 1, i.e. row 1 + 3 = 4
acc[:, 1]   # column θ = π/2: one vote each at ρ = 0, 1, 2 (rows 3, 4, 5)
```

## Note

Compute `ρ` for all edge pixels and all angles as one `(P, n_theta)` matrix, then count the votes with `np.add.at` or a single `np.bincount` on flattened `(rho_bin, j)` indices.
