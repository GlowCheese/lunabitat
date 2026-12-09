## What the twenty layers were doing

The same twenty convolutions, the same optimiser, the same learning rate, the same 20 epochs. Without your layer the network gets one test picture in ten right. With it, at least 97%. Here is what changed inside: the plain network of the brief, the same network with other initial weights, and the reference, each before its first training step.

```
how much a layer's output differs          layer 1    layer 5    layer 10    layer 15    layer 20
from picture to picture
plain, PyTorch's initial weights             0.23      0.003      0.00002     2e-7        2e-9
plain, He initialisation                     0.58      0.33       0.20        0.18        0.10
with batch normalisation                     0.55      0.54       0.50        0.48        0.50

size of the gradient of a layer's weights, one batch of 64
plain, PyTorch's initial weights             9e-11     1e-10      1e-8        1e-6        3e-4
plain, He initialisation                     0.014     0.020      0.028       0.021       0.016
with batch normalisation                     0.55      0.23       0.10        0.045       0.039
```

**The first row is the failure.** PyTorch draws the initial weights of a convolution with a variance of $1 / (3 \cdot \text{fan-in})$, the fan-in being the $16 \cdot 9$ numbers that feed one output: with the ReLU behind it, each layer hands on about a third of the spread it receives, as the brief measured. Ten layers in, the pictures cannot be told apart, and the biases are all there is. The gradient row tells the same story backwards.

**The second row is the other cure**, and it deserves to be taken seriously. He, Zhang, Ren and Sun (2015) worked out the variance that makes a ReLU layer hand on *all* of what it gets: $2 / \text{fan-in}$, six times PyTorch's default. With it they trained plain networks of up to 30 layers that would not start with the initialisation in use before. (What it keeps is the size of the numbers. The differences between pictures still fade in its row, by a factor of 6 over twenty layers instead of a hundred million.) In PyTorch it is one line, `nn.init.kaiming_normal_`, and on this checkpoint it can pass without any normalisation:

```
AdamW, one cycle up to                    0.001             0.003             0.01              0.03
plain, PyTorch's initial weights      10 – 89   (0)     10 – 10   (0)     10 – 10   (0)     10 – 10   (0)
plain, He initialisation              96.2 – 98.0 (4)   94.2 – 98.8 (8)   10 – 98.2 (4)     10 – 10   (0)
plain, identity start                 98.5 – 99.5 (9)   97.4 – 99.7 (9)   98.8 – 99.5 (9)   10 – 70   (0)
with batch normalisation              97.6 – 99.1 (9)   98.7 – 99.8 (9)   98.9 – 99.9 (9)   99.2 – 99.9 (9)
```

Each cell is nine runs of 20 epochs, three seeds on each of the three tests: the worst and the best accuracy in percent, and in brackets how many of the nine reached 97%. Counts move by one or two from one batch of nine runs to the next, and with details such as the biases' initial values. The pattern across the rows is what holds.

Read the table along its rows. He initialisation has one learning rate at which it gets over the bar on most runs. A factor of three below, it is too slow for 20 epochs. A factor of three above, some runs fall back to one in ten and never recover, and at 0.03 all of them do.

The third row is a start of another kind: every convolution but the first begins as "copy the input", a 1 in the middle of each channel's own kernel (`nn.init.dirac_`) plus noise of standard deviation 0.01, with the biases at zero and the first layer He-initialised. It needs no normalisation either, and at 0.001–0.01 most of its runs pass, but how many depends on details such as the noise and the biases it starts with. At 0.03 it breaks like the others. The last page comes back to it.

Batch normalisation passes on nearly every run at every rate, from initial weights nobody thought about. Its weakest column is the slowest rate, 0.001, where it is only just over the bar.

That is the difference between a start and a layer. An initialisation sets the scale of every layer at step 0. Then training moves the weights, and nothing holds the scale. The normalisation layer sets it again at every step. (It holds the forward scale exactly and the backward one only roughly: in the last row of the first table, the gradient of the first layer is still several times that of the last.)

<!-- page -->

## Why the learning rate can be larger

The first page after checkpoint 1 ended on an odd fact: with a batch normalisation behind it, the size of a convolution's weights does not matter on the way forward, and on the way back, weights that are 10 times larger get a gradient that is 10 times smaller.

Follow that through one step that is too large. In a plain network, weights that are too large make a layer's output too large, the next layer multiplies that, and after twenty layers the scores are enormous and the loss with them. Or the step throws a layer's outputs below zero for every picture, its ReLUs go dark, and no gradient comes back through it to repair anything. Either way the network ends at one in ten and stays there, as the He-initialised one does on its bad runs at a learning rate of 0.01.

With normalisation, the same step makes the weights longer, and nothing else: the output of the layer is rescaled before anyone sees it. Longer weights then get smaller gradients, and a step of the same length turns a longer vector by a smaller angle. The network has a brake that a plain one lacks: every step that was too bold makes the following ones more careful. You can watch it in the reference. Trained up to 0.01, the weight vectors of its convolutions end 1.4 times as long as they began on average, and almost twice as long in the last layers. Trained up to 0.001, they end as long as they began.

## What the papers say

**Ioffe and Szegedy (2015)** introduced the layer. Their explanation was that each layer has to keep adapting to inputs whose distribution changes as the layers before it learn. They called this *internal covariate shift*, and normalised each layer's inputs to reduce it. They reported what you have just measured: much higher learning rates, far less care about initialisation, and on ImageNet the accuracy of their baseline in a fraction of the training steps.

**Santurkar, Tsipras, Ilyas and Mądry (2018)** tested that explanation. They added noise after the normalisation layers on purpose, so that the distribution each layer saw kept shifting, and the networks trained about as well as before. What they measured instead is that normalisation makes the loss change more smoothly and more predictably along the direction of a step. A smoother loss is one on which a larger step can be trusted, and that fits what you measured. The layer works; why it works is still argued about, and "internal covariate shift" is best read as the name of the paper's idea, not as a settled fact.

**ResNet (He, Zhang, Ren and Sun, 2015)** puts a batch normalisation after every convolution and before the ReLU, exactly where yours are. The same paper reports that this is not enough for great depth: its plain networks had normalisation and healthy signals in both directions, and still the 34-layer one trained to a higher *training* error than the 18-layer one. You can see the beginning of that here. With 40 layers instead of 20, the reference's recipe gets 98.0 to 98.5% on the first test where 20 layers get 99.4 to 99.6%, and its training loss ends ten times higher. Normalisation made twenty plain layers trainable. It does not make every depth trainable.

<!-- page -->

## Two functions, and the bugs between them

To hand the network in, you had to turn each batch normalisation into the judge's `a` and `b`:

$$a = \frac{\gamma}{\sqrt{\text{running var} + \varepsilon}} \qquad b = \beta - a \cdot \text{running mean}$$

This is called **folding**, and it is what every deployed network does. One step further, `a` can be multiplied into the kernel and `b` becomes its bias: at test time the layer costs nothing at all. Frameworks do this when they export a model ("fuse conv and bn").

It only works because the layer in use is a different function from the layer in training. Here is what each of the classic mistakes costs: one training of the reference on each of the three tests, handed in or used in different ways, in percent of the test pictures.

```
handed in as the judge's network                              test 1    test 2    test 3
with the running statistics, as the reference does             99.3     100.0      99.6
with the statistics of all 4000 training pictures              99.3     100.0      99.7
with the statistics of one training batch of 64                99.2      99.9      99.7
with the statistics of 8 pictures                              98.5      90.0      98.1
with the statistics of 64 pictures of one class                88.8      89.7      81.0
with the statistics of a single picture                        80.8      43.6      59.3
with gamma and beta alone                                      10.0      11.2      10.0

used in PyTorch, left in training mode
the 1000 test pictures as one batch                            99.2     100.0      99.7
shuffled, in batches of 8                                      96.7      96.7      97.8
sorted by class, in batches of 100                             39.3      39.6      36.4
one picture at a time                                          43.3      56.7      35.7
```

The upper half is what you could have handed in. The statistics need not be the running ones, but they must be the statistics of data that looks like the data. One mixed batch of 64 is enough. One class is not: a batch of crosses has other channel means than a batch of everything. And $\gamma$ and $\beta$ alone are the layer with its normalisation left out.

The lower half is the bug that needs no hand-in: forgetting `model.eval()`. The network then normalises every test batch with that batch's own statistics. A large mixed batch hides the mistake completely. A sorted batch does not, and a single picture gives a channel 784 numbers at the first layer and 49 at the last to take a mean and a variance from. The usual symptom is an accuracy that depends on the batch size at test time, or on the order of the test set. If you ever see that, this is why.

The third member of the family is a **stale record**. The running averages describe roughly the last twenty batches, and while the weights are still moving fast, those batches went through other weights than the final ones. Train the reference at a constant learning rate of 0.03 instead of the one-cycle schedule and stop after 20 epochs: used with its running statistics it gets 98.9, 89.7 and 95.9% on the three tests. The same weights with fresh statistics, taken from the test pictures as one batch, get 99.1, 98.9 and 98.1%. Nothing is wrong with those weights. Their record is out of date. A schedule that ends at a small learning rate, as the one-cycle schedule does, lets the record catch up: for the reference the two ways of measuring agree to a tenth of a percent.

## Normalising without a batch

Everything awkward about this layer comes from the batch. Later layers keep the normalisation and take the statistics from somewhere else, so that one picture is enough and training and use are the same function:

- **Layer normalisation** (Ba, Kiros and Hinton, 2016) takes the mean and variance over all the features of one example. It was made for recurrent networks, where a batch statistic per time step is awkward, and it is the normalisation of transformers.
- **Instance normalisation** takes them over the pixels of one channel of one picture: your checkpoint 1 with $N = 1$, used the same way in training and afterwards.
- **Group normalisation** (Wu and He, 2018) splits the channels into groups and takes them over one group of one picture. Its paper shows the error of batch normalisation growing as the batch shrinks towards 2 pictures, while group normalisation does not care: the reason detection and segmentation networks, which train on a few large pictures at a time, often use it.

They could not be handed in here, though, and that is their price: their statistics are computed again for every picture at test time, so they cannot be folded into fixed numbers. Batch normalisation is free once the network is trained and has two modes to get wrong. The others have one mode and are paid for on every use.

## What this leaves open

Could you have passed without the layer? Yes, and the judge would not have known. The first page showed He initialisation and the identity start doing it on most runs. A third way is simpler still: **a network that is deep only in name**. Train the six layers of the brief, exactly as PyTorch initialises them, and hand them in with fourteen layers between them that copy their input: a 1 in the middle of each channel's own kernel, `a = 1`, `b = 0`. A ReLU leaves numbers that are already non-negative alone. Nine runs of nine pass, between 98.4 and 99.7%.

The last one is not a trick of this judge. It is the thought experiment the ResNet paper opens with: a deep network that copies a shallower one and fills the rest with identity layers fits the training data at least as well as the shallower one, so a deeper network should never train to a higher error. Yet training does not find that network. The identity start hands it over as the place to begin, and it carries further than normalisation does: the plain 40-layer network started that way gets 99.2 to 99.7% on the first test, with no normalisation at all. A **residual connection** writes the same idea into the architecture instead of the initial weights: every block computes "the input, plus a correction", so that copying is what a block does before it has learned anything. ResNets use it together with batch normalisation, and a later problem can pick up there.

When a paper's block reads "conv, BN, ReLU", you now know what the middle box does in each direction, what it costs, and what the network was like without it.
