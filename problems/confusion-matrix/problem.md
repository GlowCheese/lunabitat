---
title: Confusion Matrix
tier: 1
rating: 800
tags: [metrics, classification, vectorization]
skills: [confusion-matrix, scatter-add]
gist: Confusion matrix of integer class labels against predictions.
composer: Opus 5.5
tolerance: 0
tables: [expected]
samples: [0, 2]
---
Before trusting a classifier's accuracy, look at its **confusion matrix**: which classes it mixes up, and how often. It is the starting point of precision, recall and per-class IoU.

$M[i, j]$ is the number of samples whose true class is $i$ and predicted class is $j$. The diagonal holds the correct predictions.

## Task

```python
def solve(y_true: np.ndarray, y_pred: np.ndarray, num_classes: int) -> np.ndarray
```

- `y_true`, `y_pred` have shape `(N,)`, integers in $[0, \texttt{num\_classes})$, $1 \le N \le 5\,000\,000$, $1 \le \texttt{num\_classes} \le 1000$.
- Return a `(num_classes, num_classes)` integer array.

## Example

```python
solve(np.array([0, 0, 1, 2, 2]), np.array([0, 1, 1, 2, 0]), 3)
# [[1, 1, 0],
#  [0, 1, 0],
#  [1, 0, 1]]
```

## Note

Each pair $(i, j)$ is one number `i * num_classes + j`; a single `np.bincount` counts them all.
