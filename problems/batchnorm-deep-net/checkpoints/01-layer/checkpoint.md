---
title: One layer, forward and backward
kind: code
samples: [0, 1, 23]
---
In a network, batch normalisation is one more layer between a convolution and its ReLU. Like every layer it has two jobs (`conv-backward`): on the way forward it turns its input into its output, and on the way back it is handed the gradient of the loss with respect to its output and owes the gradient with respect to its parameters and to its input. Here you write both, for the layer as it runs **during training**.

## Forward

The input `x` has shape `(N, C, H, W)`: a batch of `N` feature maps with `C` channels. Each channel is treated on its own, and all its numbers in the batch are treated alike, wherever they are: channel $c$ has $m = N \cdot H \cdot W$ numbers $x_{ncij}$, and the layer computes their mean and their variance,

$$\mu_c = \frac{1}{m} \sum_{n,i,j} x_{ncij} \qquad \sigma_c^2 = \frac{1}{m} \sum_{n,i,j} (x_{ncij} - \mu_c)^2$$

normalises with them, and then scales and shifts with its two parameters per channel, $\gamma_c$ and $\beta_c$:

$$\hat{x}_{ncij} = \frac{x_{ncij} - \mu_c}{\sqrt{\sigma_c^2 + \varepsilon}} \qquad y_{ncij} = \gamma_c \, \hat{x}_{ncij} + \beta_c$$

Three conventions, each of them a classic way to be slightly wrong:

- the statistics run over the batch **and** both image axes: one mean and one variance per channel, not one per pixel position and not one per picture;
- the variance divides by $m$, not by $m - 1$;
- the small constant $\varepsilon$ is added to the variance, under the root. It keeps the division alive for a channel that does not vary at all.

Whatever the channel looked like on the way in, on the way out it has mean $\beta_c$ and, up to $\varepsilon$, standard deviation $|\gamma_c|$. The layer before no longer decides the scale of what the next layer sees: two learned numbers per channel do.

## Backward

The rest of the network turns `y` into one number, the loss $L$. Backpropagation brings `dy`, with $dy_{ncij} = \partial L / \partial y_{ncij}$, and the layer owes three gradients:

- `dgamma` $= \partial L / \partial \gamma$ and `dbeta` $= \partial L / \partial \beta$, each of shape `(C,)`;
- `dx` $= \partial L / \partial x$, of the shape of `x`.

The first two are an ordinary scale and shift. The third is the reason this checkpoint exists. In every layer you have met so far, the output for one picture depended on that picture alone. Here $\mu_c$ and $\sigma_c^2$ are computed from the whole batch, so every $x$ of a channel has a say in every $y$ of that channel: in its own $y$ directly, and in all of them through the mean and through the variance. The chain rule has to follow all three roads.

## Task

```python
def solve(x: np.ndarray, gamma: np.ndarray, beta: np.ndarray, eps: float, dy: np.ndarray) -> np.ndarray
```

- `x` and `dy` are float64 arrays of shape `(N, C, H, W)`, with `1 ≤ N ≤ 128`, `1 ≤ C ≤ 512`, `1 ≤ H, W ≤ 64` and at most 524 288 numbers in all.
- `gamma` and `beta` are float64 arrays of shape `(C,)`. A `gamma` may be zero or negative.
- `0 ≤ eps ≤ 0.1`. A channel may be constant, or hold a single number (`N = H = W = 1`); `eps` is positive whenever a variance is 0.
- Return one flat array of `2·N·C·H·W + 2·C` numbers: `y`, then `dx`, then `dgamma`, then `dbeta`, each flattened in row-major order, that is `np.concatenate([y.ravel(), dx.ravel(), dgamma, dbeta])`.

Only numpy is available.

## Judging

Every number must be within `1e-6 · max(1, |expected|)` of the reference. A wrong answer names the first wrong entry of each of the four parts and says which of them are right.

## Example

One channel, two 2×2 maps, and `eps = 0` so that the numbers stay whole:

```python
x = np.array([2.0, 4, 4, 4, 5, 5, 7, 9]).reshape(2, 1, 2, 2)
gamma, beta, eps = np.array([2.0]), np.array([1.0]), 0.0
dy = np.zeros((2, 1, 2, 2)); dy[1, 0, 1, 1] = 8.0      # the loss looks at one output only
solve(x, gamma, beta, eps, dy)
# y      = [-2, 0, 0, 0, 1, 1, 3, 5]
# dx     = [ 2, 0, 0, 0, -1, -1, -3, 3]
# dgamma = [16]        dbeta = [8]
```

The eight numbers have mean 5 and variance 4, so $\hat{x}$ is `[-1.5, -0.5, -0.5, -0.5, 0, 0, 1, 2]` and `y = 2·x̂ + 1`. (PyTorch's own layer refuses `eps = 0` while training; to compare with it, use a tiny `eps` such as `1e-12`.)

Now the way back. Only the last output is in the loss, and yet four other inputs get a gradient. Raise the 2 in the corner, and the mean rises and the spread shrinks, which moves the last output although its own input stayed where it was. (The three 4s get exactly 0: for them the pull through the mean and the pull through the spread happen to cancel.) A layer with a fixed scale and shift would answer `dx = [0, 0, 0, 0, 0, 0, 0, 8]`, since $\gamma / \sigma = 1$. The true last entry is 3, not 8: raising the 9 also drags the mean up after it and widens the spread, and both take back part of what the input gained.

## Note

- **Follow the graph.** Write the forward pass as small steps (the mean, the centred values, the variance, the root, the division, the scale and shift) and walk it backwards one step at a time, as in `mlp-backprop`. Wherever a value was used twice on the way forward, its gradients from the two uses add up on the way back. The centred values are used twice, and `x` is used twice.
- **Two checks that need no answer.** Add the same number to every $x$ of a channel and its $y$ does not change at all, so the loss cannot either: the entries of `dx` in a channel must **sum to 0**. Multiply the centred values of a channel by a factor and, with `eps = 0`, nothing changes either: the sum of `dx · x̂` over a channel must be 0 as well. The example passes both. An answer that treats the statistics as constants passes neither.
- **A numerical check.** Take $L = \sum y \cdot dy$ for your fixed `dy`, so that $\partial L / \partial y$ is exactly `dy`. Nudge one entry of `x` up and down by a small $h$, run your forward pass both times, and compare $(L_+ - L_-) / 2h$ with your entry of `dx`.
- **Once it works, tidy it.** The step-by-step gradient of `dx` collapses into a single line per channel, and the two checks above are a strong hint at its shape. The page after this checkpoint writes it out and reads it.
- `gamma` has shape `(C,)` and `x` has shape `(N, C, H, W)`. numpy lines a 1D array up with the **last** axis.
- The result page draws the sample tests. In the third, the batch is one small photograph at four exposures and the loss looks at the first of them only: see where the gradient lands.
