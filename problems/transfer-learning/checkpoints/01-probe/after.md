## What the 128 numbers know

Your layer is 2580 numbers, fitted to 100 pictures, and it gets at least 93% of pictures it has never seen right, of runes its backbone has never seen. The network you trained from scratch had forty times as many numbers to fit. It got about 60% with a first recipe and about 90% with the best one we found.

Go back one page and look at the two rows under your mistakes. Each takes the same test pictures and shows the four training pictures closest to each one.

- **By pixels**, the closest pictures are those with a similar background and their ink in roughly the same place. Which rune it is plays no part. Taking the class of the closest training picture gets 9% of the sample's test pictures right, barely better than the 5% of a guess.
- **By the backbone's features**, the closest pictures are drawings of the same rune: larger, thinner, turned, elsewhere on the canvas, among other stray strokes. The same rule now gets 92%.

So the backbone has already done the hard part. In its 128 numbers, drawings of one rune lie close together and drawings of different runes lie apart, and it does this for runes that were not among its 200. Nobody told it what to look for. To tell 200 of them apart in 560 000 drawings it had to learn what all runes are made of, and what never matters: where the rune lies, how thick the chalk is, how the hand wobbled, which strokes are strays. Your twenty runes are made of the same things.

That is why a linear layer is enough, and why five pictures of a rune are enough for it. There is almost nothing left to learn: one direction in a space of 128 for each rune. The scratch network had to learn the hard part as well, and 100 pictures hold little of it.

<!-- page -->

## Where in the backbone it is

Two more measurements, both with the reference's linear layer and both on the three tests of this checkpoint.

**The same architecture, untrained.** Give the backbone the weights PyTorch draws and probe its 128 features in the same way: 10% to 14%. The architecture alone is worth next to nothing here. What you borrowed is the training.

**One block at a time.** Stop the trained backbone after block 1, 2, 3 or 4, take the largest value of each channel there, and probe those:

- block 1, 16 features: 17%;
- block 2, 32 features: 65% to 71%;
- block 3, 64 features: 93% to 94%;
- block 4, the 128 features you used: 98%.

A cell of the first block sees 3×3 pixels: a bit of an edge, and edges are in every rune alike. Each block sees more of the picture and puts the pieces of the one before together, and only near the end is there something that tells one rune from another. Networks trained on photographs are built up the same way, from edges and colour blobs at the bottom to parts of objects further up.

## In the papers

- **Features off the shelf.** In 2014, DeCAF (Donahue et al.) and "CNN Features off-the-shelf" (Razavian et al.) took a network trained on ImageNet, cut off its last layers much as was done here, and put a linear classifier on its features for a range of other recognition tasks. It was competitive with methods that had been built for each task by hand, and often better. Since then a backbone trained on ImageNet has been the usual starting point.
- **The linear probe as a measuring stick.** Methods that learn from pictures without labels, such as SimCLR (2020) and DINO (2021), have no accuracy of their own to report. They are compared by exactly what you just did: freeze the network, fit a linear layer to its features on a labelled set, and report that layer's accuracy. CLIP (2021), trained on pictures with their captions, reports linear probes on more than two dozen datasets.

A probe trusts the backbone completely: whatever its features do not show, no linear layer can bring back. Here that was safe. The new runes were drawn like the old ones, in the same chalk. The next twenty are not.
