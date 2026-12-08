## What the gradient says

However you wrote your backward pass, it can be folded into one line per channel. Write $g = \gamma \cdot dy$ for the gradient that arrives at $\hat{x}$, and a bar for the mean over the $m$ numbers of the channel:

$$dx = \frac{1}{\sqrt{\sigma^2 + \varepsilon}} \left( g \;-\; \overline{g} \;-\; \hat{x} \cdot \overline{g \, \hat{x}} \right)$$

Check it against your code, then read it. Two things are taken out of the gradient before it is passed on.

- **Its mean.** Add the same number to every input of the channel and the layer subtracts it again. The loss cannot depend on something the layer erases, so the gradient has nothing to say about it: `dx` sums to 0 over the channel. That was the first check of the Note.
- **Its part along $\hat{x}$.** Stretch the channel about its mean and the layer divides the stretch out again. That was the second check.

What is left is divided by the channel's standard deviation. A channel of small numbers sends a large gradient back and a channel of large numbers a small one: the layer rescales on the way back as it does on the way forward.

Two consequences are worth carrying into a network.

**The layer in front loses two decisions.** A convolution followed by this layer cannot choose the mean of its output channels, or their scale: both are replaced, by $\beta$ and $\gamma$. Its bias is dead weight. The gradient of a bias is the sum of the gradient over its channel, and you have just shown that sum to be 0. That is why networks are written `nn.Conv2d(..., bias=False)` in front of a normalisation.

**The size of the weights in front stops mattering, forwards.** Multiply all the weights of that convolution by 10. Its output is 10 times larger, the layer divides by a standard deviation that is 10 times larger, and nothing after it has changed. Backwards something does change: the same formula now divides by the larger $\sigma$, so the gradient that reaches those weights is 10 times *smaller*. Large weights get small gradients and small weights get large ones. Keep this in mind for the next checkpoint.

<!-- page -->

## The other half of the layer

What you built has an odd property for something inside a classifier: the output for one picture depends on the other pictures of the batch. While training, that is tolerable, even useful. When the network is used, it is not. A picture's class must not depend on what else was in the batch, and there may be no batch at all: one picture has $m = H \cdot W$ numbers per channel to take statistics from, and after a global pool it has one.

So the layer has a second mode, and it is a different function.

**While training** it does what you wrote, and on the side it keeps a running average of the statistics it sees. In PyTorch, after every batch:

```python
running_mean = (1 - momentum) * running_mean + momentum * batch_mean
running_var  = (1 - momentum) * running_var  + momentum * batch_var     # here PyTorch divides by m - 1
```

with `momentum = 0.1`, starting from a mean of 0 and a variance of 1. These two arrays are not parameters: no gradient reaches them, and the optimiser never sees them. They are a record of what the channel looked like lately.

**When the network is used** (`model.eval()`), the batch statistics are not computed at all. The layer normalises with its record:

$$y = \gamma \cdot \frac{x - \text{running mean}}{\sqrt{\text{running var} + \varepsilon}} + \beta$$

Every number on the right except $x$ is now fixed. The output for a picture depends on that picture alone, the coupling you differentiated through is gone, and the layer is one multiplication and one addition per channel.

A network can be trained with one of these functions and used with the other only because, by the end of training, the batches and the record agree. When they do not, the network is fine in training and wrong in use, without any error message. That is the best-known family of bugs around this layer, and it has three members: a network left in training mode when it is used; a record that is stale, because the weights moved faster than the average could follow; and batches at training time that do not look like the data as a whole (too small, or all of one kind).

## Next

So far this has been one layer on its own, and nothing here says why anybody would want it. The next checkpoint puts it to work: a network to train on the GPU, in PyTorch, where `nn.BatchNorm2d` is your layer with both of its modes.
