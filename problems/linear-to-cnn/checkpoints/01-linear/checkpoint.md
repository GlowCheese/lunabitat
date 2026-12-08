---
title: Softmax regression by hand
kind: code
time_budget: 60
samples: [0]
sample_expected: false
---
A **linear classifier** scores every class with a weighted sum of the pixels: one weight per pixel and class, plus one bias per class. It is the simplest model that learns from examples, and the last layer of almost every network is still exactly this.

Flatten a picture row by row into a vector $x$ of $D$ numbers and scale it to $[0, 1]$ (pixel / 255). With weights $W$ of shape `(D, 10)` and a bias $b$ of shape `(10,)`:

- the **scores** are $z = x W + b$, one number per class; the predicted class is $\operatorname{argmax}(z)$;
- **softmax** turns the scores into probabilities: $p[k] = \exp(z[k]) / \sum_j \exp(z[j])$;
- the **cross-entropy** loss of a picture whose true class is $y$ is $-\log p[y]$, and the loss of a training set is the mean over its pictures.

**Softmax regression** starts from some $W$ and $b$ (zeros will do) and moves them, step after step, a little way against the gradient of that loss. Derive the gradient yourself and write the loop.

## Task

```python
def solve(train_images: np.ndarray, train_labels: np.ndarray) -> np.ndarray
```

- `train_images` has shape `(N, 20, 20)`, dtype `uint8`, with $N = 3000$: 300 pictures of each class, shuffled. The glyph is centred, give or take 1.5 pixels.
- `train_labels` has shape `(N,)`: the class id of each picture, `0..9`.
- Return the trained weights as one real array of shape `(D + 1, 10)`, where $D = 400$: rows $0, \dots, D-1$ are $W$, the last row is $b$.

Only numpy is available.

## Judging

Every test has 2000 hidden test pictures, drawn the same way as its training pictures. For each of them the judge computes

```python
z = (image.reshape(D) / 255) @ weights[:D] + weights[D]
```

and takes `argmax(z)`. A test passes when at least **95%** of the 2000 are right. There are 3 tests, and `solve` gets **60 seconds** for each: a fixed budget, whatever the reference takes.

The sample's `.npz` also holds that test's hidden pictures (`_test_images`, `_test_labels`), so you can measure your accuracy before you submit.

## Example

One picture, three classes for brevity, to check your softmax and your loss against:

```python
z = np.array([2.0, 1.0, 0.0])
p = softmax(z)          # [0.6652, 0.2447, 0.0900]
loss = -np.log(p[0])    # 0.4076, if the true class is 0
```

## Note

- The derivation hinges on one result: the gradient of a picture's loss with respect to its scores is $p - \operatorname{onehot}(y)$. Derive it (write $\log p[y]$ as $z[y] - \log \sum_j \exp(z[j])$), then carry it back to $W$ and $b$ with the chain rule.
- `exp` overflows on large scores. Softmax does not change when you subtract the same number from all the scores of a picture; choose that number well.
- All 3000 pictures in one step give a smooth but slow descent; small random batches give many cheap, noisy steps. If your accuracy stalls under the bar, print the loss every so often before changing anything else: the learning rate and the number of steps decide more than anything clever.
- The result page draws the sample test for you: every column of your $W$ as a 20×20 picture, and class by class the test pictures your weights got wrong. It is worth a look whenever a submission falls short.
