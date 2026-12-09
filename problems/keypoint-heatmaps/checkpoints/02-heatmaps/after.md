## Why a map and not eight numbers

The network of checkpoint 1 put one corner in 25 within half a pixel. From the same number of pictures, yours puts at least 85% there. This is the reason pose estimators and face-landmark detectors output heatmaps, and the numbers below, all from the reference and its variants, show where the difference comes from.

### Only the ending changed

Take the reference of checkpoint 1 and keep its five convolutions exactly as they are. Remove the flatten and the linear layers. In their place put a 1×1 convolution that makes four 12×12 heatmaps, and read them with a soft-argmax. Train it the same way.

- with the linear layers: a median error of 2.1 pixels, 4% of the corners within half a pixel;
- with heatmaps and a soft-argmax: a median error of 0.38 pixels, 66% within half a pixel.

The convolutions were never the problem. They knew where the corners were all along, to a fraction of a cell, and the linear layers could not get it out of them in one step. Regression can also get there in two steps: crop a small window around the first guess and regress again inside it. Inside the window the corner is always near the same place, so the linear layers have little left to learn about places. That is DeepPose's cascade, and it passes this bar too. A soft-argmax has nothing to learn about places: the position of a cell is its index, the $i$ and $j$ of the formula.

### Move the card, and the answer moves

After checkpoint 1 you saw the regression network trained on cards in the left half of the picture: 2.8 pixels of error on the left, 25 on the right. The same experiment with the reference of this checkpoint, trained without its mirrored copies so that it never sees a card on the right:

- cards on the left: a median error of 0.27 pixels;
- cards on the right: a median error of 0.27 pixels.

There is no weight anywhere in this network that belongs to a place. A convolution treats every position alike, so shifting the card shifts the heatmap (exactly for shifts of whole 8-pixel cells, and very nearly for any other), and the soft-argmax follows it. That is translation **equivariance**, kept from the first layer to the answer. The classifier of `linear-to-cnn` threw the *where* away with a global pool because it had no use for it. The regression network kept it and then pushed it through weights tied to places. A heatmap simply never leaves the map.

It also makes much more of every picture. For the linear layers a training picture was eight numbers to hit. For a heatmap every cell of the map hears about it: the cells at the corner are pushed to hold the weight, every other one to give it up.

<!-- page -->

## Reading the peak

### Hard and soft

Take the reference's network one step further up, to heatmaps as fine as the picture, and train it the same way (30 epochs, so the finer maps still fit the time budget). Then read the same heatmaps in two ways:

- with a soft-argmax: 95% of the corners within half a pixel;
- with a hard argmax, the cell of the largest value: 62% within half a pixel, and 99% within one.

It is within one pixel nearly every time, and that is not enough: even a hard argmax that always picked the nearest pixel would find only 78.5%. Plotted the way the result page plots errors, they spread over a square one pixel wide instead of gathering at its centre.

The soft-argmax reads the whole map: a corner a third of the way from one cell to the next can show as two cells sharing the weight two to one. And because it can be differentiated, nobody has to decide what a good heatmap looks like. The loss is the distance in pixels, and the network shapes its map to make that small. Draw $p$ for a few test pictures: it is often not a tidy blob.

The older recipe does decide. It paints a small Gaussian blob on every keypoint and trains the network to reproduce the painting, with a squared error between the two maps, and then takes the peak. On these pictures, at full resolution, that puts 54% of the corners within half a pixel.

The soft-argmax has one weakness you did not meet here: it answers with a mean. Two cards in the picture give two bumps in the map, and the mean of two bumps lies between them, where there is nothing. Networks that have to find many objects go back to peaks, and repair the lost fraction of a cell another way.

### How fine a map

The soft-argmax can only be as precise as the map lets it. The reference's network, stopped at different resolutions on its way back up and trained without mirrored copies:

- 12×12 heatmaps, cells of 8 pixels: 66% within half a pixel;
- 24×24: 83%;
- 48×48, the reference: 90%;
- 96×96: 93%.

But a cell must also see far, to tell the card's corner from a pen's end and the top-left corner from the top-right, and seeing far is what pooling is for. So the network goes down to see and comes up again to say exactly where, and on the way up it takes the fine maps from the way down with it. Without the skips the same network still passes, at about 88%: here they are worth about five points.

### In the papers

- **DeepPose** (2014) regressed joint coordinates from a CNN, as you did in checkpoint 1, and then regressed again from crops around its first guesses: a crop puts the joint near a fixed place, which is just what the linear layers needed. It works, at the price of one crop and one network pass per keypoint and stage. Within a year or two heatmaps, which get every keypoint in one pass, had replaced it.
- **Stacked Hourglass** networks (2016) are the down-and-up network of this checkpoint, with skip connections, several of them one after the other. They paint Gaussian blobs at a quarter of the input's resolution and read the peak; their code shifts it a quarter of a cell towards its higher neighbour, a hand-made repair of what the hard argmax loses.
- **HRNet** (2019) does not go down and come back up: it keeps a high-resolution branch running from its stem to its end, at a quarter of the input's resolution, beside the coarser ones, and lets them exchange what they know. Now you know what it is protecting.
- **Integral Human Pose Regression** (2018) is the soft-argmax by another name: the "integral" is the mean position under the softmax.
- **CornerNet** and **CenterNet** (2018, 2019) find objects as keypoints: a heatmap of box corners or of centres, peaks instead of a mean because there are many objects, and a small regressed offset in every cell to undo the stride.

When a paper's network ends in $K$ maps instead of $2K$ numbers, you now know what that buys: an answer that stays where the evidence is, learnt once for every position, as fine as the map.
