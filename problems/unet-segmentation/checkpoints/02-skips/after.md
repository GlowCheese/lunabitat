## What crosses the skip

If you handed the decoder the encoder's maps, what you added has a name: **skip connections**. The reference of this checkpoint is the reference of the last one with three lines added and the decoder's input channels widened, so that each block of the decoder gets the encoder's map of its own size next to the upsampled one. Here are the two side by side on the sample test, both trained on its scenes for 60 epochs:

```
                                         without skips   with skips
mean IoU                                     0.846          0.984
disc                                         0.959          0.993
star                                         0.907          0.992
wire                                         0.687          0.978
speck                                        0.593          0.951
pixels along an outline that are right       87.2%          99.4%
```

### Two maps, one question each

Take the last block of the decoder, at 64×64. It now has two inputs.

- **The upsampled map** has been through the bottleneck. It knows *what*: a star around here, a wire somewhere in this patch. It is blurred, because every one of its values was an 8×8 cell three steps ago.
- **The encoder's first map** is two convolutions away from the pixels. Each of its values has seen a 5×5 window, so it knows *where*: an edge runs through exactly this pixel. Of what, it cannot tell.

Neither can do the job alone, and you have seen both try. A network with only the second kind of knowledge is four convolutions and no pooling: it scores 0.59 on the blobs of checkpoint 1, guessing at every inside. A network with only the first is the left column of the table. Put side by side, the two leave the block an easy question: this edge, to the pixel, belongs to the star that the coarse map says is here. The skip does not make the decoder better at redrawing detail. It spares the decoder the redrawing: the detail was never sent through the bottleneck.

### How fine a skip has to be

Which of the three skips does the work? Take them away one at a time:

- only the 64×64 skip: 0.982, as good as all three;
- only the 16×16 skip: 0.929. The finest map the decoder is handed has cells of 4×4 pixels, and a wire is thinner than that.

The decoder draws as finely as the finest map it gets. In these small scenes one skip carries nearly everything. A network that pools five times, on photographs, has something at every level that the others lack, and uses them all.

### Why not pool less

Because without skips every pool is a trade, and on real photographs no number of pools is right for both needs. The same network without skips, with fewer levels, trained the same way:

```
                mean IoU   square   wire
three pools       0.846     0.95    0.69
two pools         0.933     0.97    0.86
one pool          0.907     0.86    0.89
```

Each pool taken away gives the wires back some of their "where". Take away two and the squares fall instead: a cell now sees too little of a shape to tell a square from a disc. Two pools is the best compromise here, and it can be bought further: trained twice as long it reaches 0.953, and twice as wide as well 0.97, which passes this checkpoint, for four or five times the computing of the network with skips, close to the time budget. That road is open only because these scenes are 64×64 and their shapes 30 pixels across, so a 16×16 map still sees enough. A photograph has things hundreds of pixels across, its networks shrink it 16 or 32 times, and no compromise is left. Skips let a network pool as much as the "what" asks for and still draw to the pixel.

<!-- page -->

## The U in U-Net

Draw what you built, each level on its own line, and the name explains itself:

```
64×64   encoder block ──────────── skip ───────────▶ decoder block ──▶ class scores
            │ pool                                        ▲ upsample
32×32       encoder block ──────── skip ───────▶ decoder block
                │ pool                                ▲ upsample
16×16           encoder block ──── skip ───▶ decoder block
                    │ pool                        ▲ upsample
 8×8                └────────▶ bottleneck ────────┘
```

This is the figure of Ronneberger, Fischer and Brox (2015), which has one level more: the *contracting path* down the left, the *expansive path* up the right, and grey arrows across marked "copy and crop". Each arrow is your `torch.cat` (they had to crop because their convolutions had no padding, so the encoder's maps were a little larger). The network was made for microscope images of cells, where the line between two touching cells is the whole task and a few pixels wide.

You will meet the same idea drawn in other ways:

- **FCN** (Long, Shelhamer and Darrell, 2015) turned a classifier into a segmentation network. Predicting from a map 32 times smaller than the picture gave blobs; its FCN-16s and FCN-8s variants add in predictions made from finer layers of the encoder: skips, joined by addition.
- **Feature pyramids** (FPN; Lin et al., 2017, made for object detection) add the encoder's maps to the upsampled ones through "lateral connections". Adding or concatenating is a detail; concatenating lets the next convolution decide how to mix the two.
- **DeepLab** (Chen et al., 2015 onwards) takes the other road: lose less resolution in the first place. It stops pooling once the map is 8 or 16 times smaller and goes on with dilated ("atrous") convolutions, which spread their nine weights apart and so see far without pooling, at the price of computing on large maps. On these 64×64 scenes that price is small: ten 3×3 convolutions with dilations up to 8, no pooling and no skips, pass both checkpoints in about the time of your U-Net. On a 512×512 photograph the same layers compute on 64 times as many pixels. Its later versions (v3+) end with a skip from an early layer all the same.
- The denoising networks inside many diffusion models are U-Nets, and so are many networks whose output is a picture the size of the input: depth maps, optical flow, restored photographs.

### What this leaves open

"Skip connection" also names something else. In a ResNet, a skip hops over two or three layers and is added back, and its job is to let very deep stacks train at all. Here a skip hops over the whole bottleneck, and its job is to carry resolution. The word is the same and the reason is not: when a paper draws an arrow around some layers, ask what it carries, and what would be lost without it.

Two things this problem did by brute force are their own subjects: a class that covers under one percent of the pixels and is learnt last (losses that weigh classes, or measure overlap directly), and outlines judged by a mean IoU that barely feels them on large shapes (boundary metrics).
