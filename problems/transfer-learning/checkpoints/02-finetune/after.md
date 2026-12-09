## What had to move

The backbone handed back as it came, with the best last layer we could give it, stopped at 85%. Yours is over 87%, and the reference at 92% to 94%, from the same 160 pictures. Go back one page: beside every class is what the frozen backbone got on it, and under the classes are test pictures on which your network and the frozen one disagree.

How much of the backbone had to be set free for that? The reference's recipe, with only some of the blocks trained and the rest left frozen (a new last layer every time):

```
trained                          accuracy on the three tests
the last layer only              81% to 84%
block 4 and the last layer       88% to 91%
blocks 3 and 4                   91% to 92%
blocks 2, 3 and 4                92% to 93%
everything                       92% to 94%

block 1 and the last layer       80% to 82%
blocks 1 and 2                   86% to 88%
blocks 1, 2 and 3                89% to 92%
```

The pen changed what the *first* layers see, and still, setting block 1 free buys nothing over a new last layer alone: blocks 2 to 4, frozen, can only read what block 1 gave them in training, so a changed block 1 is no use to them. The other way round works. Blocks 2, 3 and 4 trained with block 1 frozen do as well as everything trained, and block 4 alone, with blocks 1 to 3 exactly as they came, gets most of the way: it holds three quarters of the weights, sits right under the last layer, and learns to read what the earlier blocks put out for a hollow stroke.

This is the usual picture of a pretrained network. Its early layers are general and can often stay as they are. Its late layers are where the old task lives, and they are what a new task has to rewrite.

<!-- page -->

## How far to move

Fine-tuning has a price, and the learning rate sets it. Below, the last layer always learns at 0.01 and the backbone at the rate in the first column (in the last two rows both use the larger rate). The second column is the accuracy on this checkpoint's tests. For the third, the fine-tuned backbone is frozen again and probed on the **chalk** runes of checkpoint 1, as you did there: what is left of what it knew. The hollow column is from three runs on each of the three tests, the chalk column from one.

```
backbone's learning rate     hollow runes     chalk runes afterwards
not trained at all           81% to 84%       98%
0.0001                       83% to 87%       98%
0.001                        89% to 91%       97%
0.01 (the reference)         92% to 94%       90%
0.03                         88% to 93%       61% to 71%
0.1                          79% to 86%       52% to 56%
```

- **Too small, and the backbone does not arrive.** At 0.0001 it has hardly moved in 1000 steps. With 0.0001 for the last layer as well, the new layer hardly learns either: 43% to 53%. A layer that starts from nothing needs large steps, whatever the backbone needs.
- **Too large, and it forgets where it started.** At 0.1 the chalk runes are half gone, and the hollow ones are no better than what the same recipe gets *from scratch* at that rate (76% to 86%). The backbone's weights were overwritten in the first epochs, and the 560 000 pictures no longer count for anything. At 0.3 the training diverges and ends at 5%, a guess.
- **In between, it is a trade.** Each step up to 0.01 buys accuracy on the new pen and pays with some of the old chalk. If the hollow runes are all you want, the reference's rate is the right one. If you still needed the chalk, it would not be.

With two or three chalk pictures of each rune, a backbone trained at 0.0001 or left frozen does best (96% to 99%), and 0.01 costs a point or two. The closer the new pictures are to the old ones and the fewer there are, the less the backbone should move; papers that fine-tune usually give the backbone a smaller rate than the new layers.

## The statistics of the normalisation layers

The reference keeps its `BatchNorm2d` layers in training mode and hands in the running mean and variance they end with. With the same recipe and the layers in `eval()` mode, so that the weights are trained around the chalk statistics and those are handed back unchanged, it gets 86% to 91%: under the bar on some tests. A hollow stroke lights up the channels differently from a solid one, and means and variances recorded on chalk no longer describe what flows through the network. The statistics are not the whole story, though. Re-measure them on the hollow pictures with every weight frozen and train a new last layer: 80% to 85%, no better than the frozen backbone. Train the 480 $\gamma$ and $\beta$ as well, with the convolutions still frozen: 83% to 86%, still short.

What must not happen is a mix of the two. Fine-tune in training mode, hand in the trained weights with the *chalk* statistics, and the judge's network gets 5%, a guess: every weight has been trained for activations normalised one way, and the judge normalises them another. A network that is good in `train()` mode and useless in `eval()` mode has this trouble, whether it is handed in or not.

The opposite advice is common, and right where it is given. Detectors are fine-tuned with one or two large pictures per GPU, statistics of such batches are mostly noise (`batchnorm-deep-net`), and so their normalisation layers are frozen at the statistics of the pretraining. Here a batch is 16 small pictures of the new kind, and that is enough to measure by.

Training mode also hides a slip until the hand-in. Feed the pictures as `image / 255` and training goes as well as the reference's: the first normalisation layer rescales whatever the first convolution puts out. But the statistics it records are those of pictures scaled that way, and the judge feeds the network `image / 51 - 1`: 41% to 57%. The scaling is part of the network, as much as any weight.

<!-- page -->

## How many labels

Everything above was for eight pictures of each rune. The same four methods with fewer and with more, on hollow runes:

```
pictures     frozen backbone,     fine-tuned     from scratch,     from scratch,
per rune     new last layer                      tuned             first try
 2           65% to 70%           66% to 72%     36% to 48%        14% to 22%
 5           78% to 80%           85% to 88%     77% to 84%        49% to 52%
 8           81% to 84%           92% to 94%     88% to 92%        67% to 73%
20           86% to 87%           97%            96%               88% to 91%
50           88% to 90%           98%            98%               96%
```

"First try" is the recipe of the experiment in checkpoint 1. "Tuned" is the best we found without the backbone: 300 epochs, batches of 16, a learning rate of 0.01 and a weight decay of 0.3, thirty times PyTorch's usual.

- The fewer the labels, the more the backbone is worth. At two pictures of each rune, nothing trained from scratch is of any use, and the frozen backbone is as good as the fine-tuned one.
- The frozen backbone gains the least from more labels. Its features are fixed, and a linear layer soon has all it can use.
- Training from scratch catches up. At 50 pictures of each rune it is level with fine-tuning, and even the first recipe is nearly there. On the way, it needs tuning that fine-tuning did not: the first recipe one would try is 20 to 30 points behind the tuned one at every size up to eight.

So the honest summary of this checkpoint is not that training from scratch cannot pass it. Once tuned, it passes in nearly every run. Fine-tuning got further with the first settings tried, in a third of the epochs, and its lead grows as the labels get fewer.

## In the papers

- **Yosinski et al., "How transferable are features in deep neural networks?" (2014)** trained networks on one half of ImageNet's classes, cut them at every depth and transplanted the lower part into a network for the other half. The first layers transferred almost freely, the later ones less and less, and less still when the two halves were chosen to differ (man-made things against natural ones). Fine-tuning the transplanted layers recovered the loss, and a network started from transferred weights generalised better than one started at random, even after long fine-tuning.
- **Pretrain on ImageNet, fine-tune on the task.** R-CNN (2014) took a network trained on ImageNet classification and fine-tuned it for detection, where labelled boxes were scarce. The paper names the recipe: supervised pre-training, then domain-specific fine-tuning. For years afterwards nearly every detector, segmentation network and pose estimator started the same way. When a paper's table says "backbone: ResNet-50", it means these weights as well as that architecture.
- **Kornblith et al., "Do Better ImageNet Models Transfer Better?" (2019)** compared sixteen ImageNet networks on twelve other classification datasets, both ways you have used: a linear classifier on frozen features, and fine-tuning. Networks that were better on ImageNet were, by and large, better at both, and fine-tuning was usually ahead of the frozen features.
- **He et al., "Rethinking ImageNet Pre-training" (2019)** trained detectors on COCO from random weights and matched the ImageNet-pretrained ones, given a longer schedule and normalisation suited to it. Pretraining made training converge faster. Training from scratch still caught up on a tenth of COCO; only when the labelled set was cut to about a thousand pictures did pretraining win clearly. That is the table above: with enough labels and enough training the head start disappears, and with few it is most of the result.

When a paper builds on a backbone, three questions tell you how to read it: what the backbone was trained on, how far the new pictures are from those, and how much of it was allowed to move.
