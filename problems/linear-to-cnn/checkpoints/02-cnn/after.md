## Why the network is built this way

Trained on these pictures, the classifier of checkpoint 1 gets every training picture right and one test picture in ten. What you handed in gets at least 97% from the same 250 pictures. Four ideas made the difference. None of them is about glyphs: they are why vision networks look the way they do, and the numbers below show what happens without them. Two are in the architecture.

### Shared weights: one detector for every position

The linear classifier had 2304 weights per class, each tied to one pixel. What it learnt about an arrowhead at the top left told it nothing about an arrowhead anywhere else, and 25 pictures per class cannot show every glyph in every place. Hidden layers on the raw pixels do not help: their weights are tied to pixels just the same, and such a network stays at one in ten here.

A 3×3 convolution has 9 weights for each pair of input and output channel, and uses the same 9 at every position of its input (all 2304 of them in the first layer). A stroke seen once, anywhere, improves the detector everywhere: every training picture teaches every position. Move the picture and the feature map moves with it, and nothing else changes. That is translation **equivariance**.

### Pooling: throwing away the "where"

A feature map still says *where* each pattern was found, and the question was only *which glyph*. Flatten the last feature map into a linear layer and every weight of that layer is tied to a place again: position is back in the model. The reference network with that ending, trained without augmentation, gets about 30% of the test pictures right. With a global max pool in its place it is in the low 80s.

A global max pool keeps the strongest response of each feature and forgets where it was: "is there an arrowhead anywhere in this picture?" That is translation **invariance**. What follows it is checkpoint 1 again, a weighted sum and a bias per class, now over a short list of such answers instead of 2304 pixels.

The 2×2 pools on the way do a little of the same, and each halves the map, so the next 3×3 convolution takes in twice as much of the picture. In the reference, one cell of the four convolutions sees a window 3, 8, 18 and 38 pixels wide, and a glyph is at most about 20 across: first a piece of a stroke, in the end the whole glyph.

<!-- page -->

## Why it is trained this way

The architecture decides what a network can learn from 250 pictures. Two more ideas decide whether it does, and within 20 seconds.

### Normalisation: a steady scale from layer to layer

The input of every layer is the output of the layers before it. Left alone, the size of those numbers depends on all the earlier weights, drifts while they are trained, and differs from layer to layer. Each layer chases a moving input, and one learning rate cannot suit them all. The reference without its normalisation layers lands around 96%, mostly under the bar, and a couple of points apart from one seed to the next.

Batch normalisation rescales each channel to mean 0 and variance 1 over the batch, then lets the layer learn a scale and a shift of its own. Every layer sees inputs of the same steady scale from the first step to the last, and that is what makes a high learning rate and a short schedule safe. Subtracting the mean of the training pixels and dividing by their standard deviation before the first layer is the same idea, applied to the input.

### Augmentation: more examples from label-preserving changes

The reference has about 240 000 weights and 250 pictures to fit them to, and it can simply memorise those. Without augmentation it reaches 100% on its training pictures and stays in the low 80s on the test pictures, and training longer makes it worse, not better: the pictures lack variety.

A shift does not change which glyph a picture shows, so shifting every batch by a random few pixels hands the network a picture it has not seen at every step, for free. That alone takes the reference from the low 80s to 99%. The convolutions treated all positions alike before, so the shifts have little to teach about position. What they change is how each picture falls on the pooling grid and against the border, never the same way twice, and that is enough to make 250 pictures impossible to memorise: shifts of 2 pixels do nearly as well as shifts of 8.

Which changes keep the label is knowledge about the task, not about networks. A shift does here, and a quarter turn does not: it makes an arrow pointing up an arrow pointing right. Augmentation can even stand in for architecture, at a price: shown shifted pictures, the network with the flattened ending climbs from about 30% to the mid-to-high 80s, learning from examples what pooling gives for free.

### What this leaves open

Convolution, normalisation, ReLU and pooling, repeated, then a global pool and a linear layer: when a paper draws that diagram, you know what each box is for, because you know what the model does without it. Later problems can take it from here: what the filters of the first layer look like once they are trained, why much deeper stacks of these blocks need skip connections, and what to do when the answer is a box or a mask and the *where* is exactly what must be kept.
