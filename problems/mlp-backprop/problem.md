---
title: A Hidden Layer by Hand
tier: 3
rating: 1500
tags: [learning, classification, neural-networks, gradients]
similar: [linear-to-cnn, conv-backward]
skills: [backprop, training-loop]
gist: Train a 2-H-C ReLU network by hand in numpy (backpropagation, softmax cross-entropy) on interleaved spiral arms and return its weights (97% on hidden points).
composer: Fable 5.2
reviewer: Opus 5.5
samples: [0]
sample_expected: false
time_budget: 60
---
A linear classifier cuts its input space with straight lines, and most classes worth telling apart are not laid out that way. Every network you will meet answers with the same two ideas: put a **hidden layer** with a nonlinearity between the input and the scores, and train all the layers together by **backpropagation**, the chain rule applied layer by layer from the loss back to the first weight. PyTorch will do the second part for you from now on. Do it by hand once, on the smallest network that needs it, and `loss.backward()` stops being magic.

The data are points of the plane, each belonging to one of $C$ classes. The classes are the arms of a spiral: every arm starts near the centre and winds 1¼ turns around the others out to radius 1, and the points are scattered a little around their arm. No straight line has one arm on one side and the rest on the other: softmax regression on the two coordinates gets about half of a 3-arm spiral right, and less with more arms. The sample's drawing shows its regions.

The network has $H$ hidden units. Its parameters are $W_1$ of shape `(2, H)`, $b_1$ of shape `(H,)`, $W_2$ of shape `(H, C)` and $b_2$ of shape `(C,)`. For a point $x$ (two numbers):

- the hidden layer computes $a = x W_1 + b_1$ and $h = \max(a, 0)$, element by element (**ReLU**): $H$ numbers;
- the output layer computes the **scores** $z = h W_2 + b_2$, one per class; the predicted class is $\operatorname{argmax}(z)$;
- **softmax** turns the scores into probabilities, $p[k] = \exp(z[k]) / \sum_j \exp(z[j])$, and the **cross-entropy** loss of a point whose true class is $y$ is $-\log p[y]$. The loss of a set of points is the mean over the points.

Start from random weights and move all four arrays, step after step, a little way against the gradient of the loss. Derive the four gradients yourself and write the loop.

## Task

```python
def solve(points: np.ndarray, labels: np.ndarray, classes: int, hidden: int) -> np.ndarray
```

- `points` has shape `(N, 2)`, dtype `float64`, with $N = 400 \cdot C$: 400 points of each class, shuffled. Every coordinate lies within $[-1.2, 1.2]$.
- `labels` has shape `(N,)`: the class id of each point, $0, \dots, C-1$.
- `classes` is $C$, $3 \le C \le 5$. `hidden` is $H$, the number of hidden units your network must have, $24 \le H \le 40$.
- Return the trained weights as one real array of shape `(2H + H + HC + C,)`: $W_1$, $b_1$, $W_2$ and $b_2$ in this order, each flattened row by row, joined end to end. That is `np.concatenate([W1.ravel(), b1, W2.ravel(), b2])`.

Only numpy is available.

## Judging

Every test has 2000 hidden test points, drawn the same way as its training points. The judge takes your array `w` apart and runs the network on them:

```python
W1, b1 = w[:2*H].reshape(2, H), w[2*H:3*H]
W2, b2 = w[3*H:3*H + H*C].reshape(H, C), w[3*H + H*C:]
z = np.maximum(test_points @ W1 + b1, 0) @ W2 + b2
```

and takes `argmax(z)` of every row. A test passes when at least **97%** of the 2000 are right. There are 3 tests, with 3, 4 and 5 classes and 24, 32 and 40 hidden units. Each has its own spiral: turned by some angle, winding one way or the other, with the class ids dealt to its arms anew. `solve` gets **60 seconds** for each: a fixed budget, whatever the reference takes.

The sample's `.npz` also holds that test's hidden points (`_test_points`, `_test_labels`), so you can measure your accuracy before you submit.

## Example

One point, three hidden units, two classes: numbers to check a forward and a backward pass against.

```python
x  = [1.0, 2.0]                 # its true class is y = 1
W1 = [[0.5,  -1.0,  0.2],       b1 = [0.0, 0.5, 0.1]
      [0.25,  0.5, -0.4]]
W2 = [[ 1.0, -1.0],             b2 = [0.0, 0.0]
      [ 2.0,  1.0],
      [-3.0,  1.0]]

a = [1.0, 0.5, -0.5]     h = [1.0, 0.5, 0.0]     z = [2.0, -0.5]
p = [0.9241, 0.0759]     loss = 2.5789

dL/dW2 = [[0.9241, -0.9241],    dL/db2 = [0.9241, -0.9241]
          [0.4621, -0.4621],
          [0.0,     0.0   ]]
dL/dW1 = [[1.8483, 0.9241, 0.0],    dL/db1 = [1.8483, 0.9241, 0.0]
          [3.6966, 1.8483, 0.0]]
```

The third hidden unit is off for this point ($a = -0.5$). It sends nothing forward, so the weights that leave it get no gradient, and it lets nothing back, so neither do the weights that enter it.

## Note

- Backpropagation is bookkeeping: walk the forward pass backwards, one line at a time. Each line owes you two things: the gradient with respect to the parameters it uses, and the gradient with respect to its input, which you hand to the line before it. The walk starts at the scores, where the gradient of one point's loss is $p - \operatorname{onehot}(y)$, as in softmax regression. A gradient has the shape of the thing it is the gradient of, and often the shapes fit together in only one way.
- Check your gradients before you train anything. Nudge one weight by $\varepsilon = 10^{-5}$ up and down and compare $(L(w + \varepsilon) - L(w - \varepsilon)) / 2\varepsilon$ with your gradient for that weight: they must agree to many digits. A backward pass that is a little wrong still brings the loss down for a while, so the loss curve will not tell you.
- Softmax regression could start from zeros. This network cannot: work out the four gradients when every weight is zero. And two hidden units that start equal stay equal for ever. The line along which unit $j$ switches on is `x @ W1[:, j] + b1[j] = 0`; a good start has those lines crossing the region where the points are, in many directions.
- `exp` overflows on large scores; softmax does not change when you subtract the same number from all the scores of a point. If the loss turns into `nan` all the same, look at the learning rate, and at whether your gradient is the mean over the batch or the sum.
- This loss has plateaus. Small random batches, a learning rate that shrinks towards the end, and far more steps than softmax regression needed (tens of thousands) is a setup that works; momentum helps. A network stuck at 90 or 96% is more often undertrained than wrong, once its gradients have passed the check above. The reference trains for under a second per test on a desktop and scores 99%. Leave weight decay out: the loss above has none, and even the 1e-3 of well-known course notes holds this network near 90%.
- The result page draws the sample test: the region your network gives to each class, the test points that fall in the wrong one, and the line of every hidden unit. The border between two regions can only bend where it crosses one of those lines. Look at where training has moved them.
