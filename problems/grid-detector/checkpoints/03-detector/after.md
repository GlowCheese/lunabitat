## Why a detector answers from every cell

Trained on these pictures, the network of checkpoint 1 scores 0.002. Yours scores at least 0.85 from the same 1000 pictures, and the reference 0.947. The numbers on these pages are all from the reference and its variants on the sample test, one run each. Another run differs by about a hundredth.

### One answer per place, not one per picture

A picture with four glyphs has four right answers, and a network with one box has to give them all at once. A grid never meets the question. Each cell is asked about its own 8×8 pixels, and for one cell there is one right answer: nothing here, or this glyph.

The grid is the better design even where one box would do. Train the reference of this checkpoint on the pictures of checkpoint 1, one glyph each, and keep its best detection for every test picture:

- right, with an IoU of at least 0.5: 97% of the pictures, against 73% for the network with one box;
- an IoU of at least 0.75: 87%, against 24%.

Three things work for it.

- **Every cell is a training example.** The network with one box learns one box from a picture. The grid learns 144 answers from it: here are its glyphs, and in the 140 or so other cells there is nothing.
- **What is learnt in one cell is known in all.** The head is a 1×1 convolution, 1290 weights used in every cell alike. The linear layers of checkpoint 1 had over a million, each tied to one place of the map.
- **Position is not learnt at all.** A cell says where the centre is inside itself, and the decoder adds the row and the column. Ask the cells for the centre in picture coordinates instead, as a fraction of the 96 pixels, and the same network scores 0.018. A convolution answers the same way wherever its cell is, so it cannot give a number that depends on where the cell is. What little it gets right it can only have read off the borders of the picture, where the padding gives the position away.

### What a cell has to see

A cell reports the whole box of a glyph whose centre it holds, and the glyph is up to 42 pixels across while the cell is 8. How much of the picture its features take in decides what it can know:

- no convolution after the last pool, a view of 22 pixels: score 0.608, with a mAP of 0.925 at IoU 0.5 and 0.291 at 0.75. It finds the glyphs and cannot say how large they are;
- one convolution, 38 pixels: 0.934;
- two, as in the reference, 54 pixels: 0.947.

Photographs hold objects from a few pixels to the whole frame. One grid cannot serve them all: on a fine map the cells see too little of a large object, on a coarse map a small object is a fraction of a cell. That is why detectors predict from several maps at once, a fine one for small objects and coarse ones for large.

<!-- page -->

## What the numbers say about the rest

### NMS, this time

Take the NMS out of the reference and its score goes from 0.947 to 0.941. In checkpoint 2 the same step was worth 0.2. What changed is the training.

You taught exactly one cell to say yes for each glyph and every other cell to say no, the neighbours included. A neighbour still fires now and then, when the centre lies close to its border, but with a low score, late in the ranking, where a false positive costs little. The detector of checkpoint 2 behaved like one whose neighbours are taught to answer too. Detectors that give every cell several anchors and train every anchor that overlaps an object well are of that kind, and they depend on NMS.

### The cut-off, and what AP rewards

The reference keeps every cell with a score of at least 0.01. Raise that cut-off and the score falls:

- at 0.01: 0.947;
- at 0.05: 0.933;
- at 0.5: 0.862.

AP walks down the ranking and adds up precision as recall grows. A doubtful detection comes late. If it is right, the curve reaches a recall it would never have reached. If it is wrong, it lowers the precision only of what comes after it, which is nothing or nearly so. Cutting it off can only lose. So AP measures how well a detector *ranks* its answers, with no cut-off to speak of, and a product that needs one picks its own point on the curve afterwards.

It also measures the boxes. The reference has a mAP of 0.995 at IoU 0.5 and 0.90 at 0.75: nearly every glyph is found, and about one box in ten is not tight. COCO averages the mAP over ten thresholds from 0.5 to 0.95 for this reason.

### The many empty cells

About 141 cells in 144 have nothing to report, and a detector that says "nothing" everywhere is right 98% of the time. The reference takes two precautions: its last layer starts with a bias of −4 for $t_o$, so that every cell begins at "nothing here", and it divides the summed objectness loss by the number of glyphs, not of cells.

Here neither is needed. With a zero bias and a plain mean over the cells, the reference scores 0.945. One cell in 45 is a mild imbalance. A detector for photographs may have a hundred thousand anchors in a picture and a handful of objects, and there the easy "nothing here" answers, each with a tiny loss, add up to more than everything else.

### Log sizes

The same goes for the log scale. Let the network put out the size in anchors directly, $w = 24\,t_w$, and it scores 0.937. The glyphs differ in size by a factor of four at most, and over such a range the two are much alike. Objects in photographs differ by a factor of a hundred, and an error of 5 pixels cannot be weighed the same on a box of 10 pixels and on one of 500.

<!-- page -->

## In the papers

- **Faster R-CNN** (2015) detects in two stages. A first head, the region proposal network, proposes a few hundred boxes that might hold an object, from anchors on a grid, and a second head on the same features classifies each proposal and corrects its box. Its box corrections are written as here: offsets relative to an anchor, sizes as logs. "One-stage" means doing without the second stage.
- **YOLO** (2016) laid a 7×7 grid over the picture and made the cell that holds the centre of an object responsible for it: the rule you trained with. It predicted square roots of the sizes rather than logs, and its paper notes that NMS adds only 2 to 3 points of mAP. You have now seen how little it does for a detector trained that way.
- **YOLOv2** (2017) is the encoding of this problem: a centre as a sigmoid offset inside the cell, a size as $e^{t}$ times an anchor, several anchors per cell, and the anchors chosen by running k-means on the boxes of the training set.
- **SSD** (2016) predicts from several feature maps of different resolution, fine ones for small objects and coarse ones for large, with anchors of several shapes in every cell. It trains on all anchors that overlap an object well, keeps only the hardest of the empty ones, at most three for each positive, and needs NMS.
- **RetinaNet** (2017) names the many empty anchors as the reason one-stage detectors were behind two-stage ones, and answers with the **focal loss**: cross-entropy times $(1 - p_t)^\gamma$, where $p_t$ is the probability given to the right answer, so that an anchor the network is already sure about counts for almost nothing. It also starts the bias of its last layer so that every anchor begins at a probability of 0.01, a precaution like the reference's.
- **CenterNet** (*Objects as Points*, 2019) drops the anchors. It predicts a heatmap of object centres for each class, as in `keypoint-heatmaps`, and at every peak a size and a small offset to undo the stride. Peaks are picked by comparing each cell with its eight neighbours, and no NMS is run.
- **DETR** (2020) goes back to the question of checkpoint 2, "which output describes which object?", and answers it without a grid: a fixed set of outputs, and a loss that first matches outputs to objects one to one, whatever their order.

When a paper draws a backbone, a few feature maps and a head that puts out $A \cdot (5 + C)$ channels, you now know what each of those numbers is, which cell is trained to say it, and what happens to it after the network.
