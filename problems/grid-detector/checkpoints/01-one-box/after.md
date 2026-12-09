## What one box costs

Your network names the glyph and puts a box on it, and on at least 60% of the pictures the box is good enough. The reference gets about three pictures in four right.

Go back one page and look at the drawings: your worst pictures, and the ones where your box is nearest to an IoU of 0.5. Then three observations about the reference, from one run on the sample test (another run differs by a few points). Your network will be much the same, and the sample lets you check.

- **The class is never the problem.** The reference names the right glyph in all 400 pictures. Every picture it gets wrong, it gets wrong by its box.
- **The boxes are roughly right, and no more than roughly.** Their median IoU is 0.65. 73% of them reach an IoU of 0.5, and 24% reach 0.75.
- **Small glyphs pay for it.** Split the test glyphs by the area of their boxes into a smaller and a larger half. In the larger half 88% of the boxes reach an IoU of 0.5, in the smaller half 59%. The error in pixels is much the same for both, and two pixels are little on a box of 40 and a lot on a box of 12.

You have seen the reason before, in `keypoint-heatmaps`. The convolutions find the glyph wherever it is. Then the linear layers have to turn "these features, in this place of the map" into coordinates, and they have a weight of their own for every feature in every place. What they learn about a glyph at the top left tells them nothing about one at the bottom right, and 1000 pictures do not show every glyph everywhere. Hand them the 12×12 map, with four times the weights to fit, and they are right on 47% of the pictures instead of 73%. Take the box from the global pool as well, with no flatten at all, and it is still right on about 70%: far fewer of its weights are tied to places, and what a pool still knows of the position it reads off the zero padding at the borders.

Such a network can be helped along. Show it every batch shifted by a random few pixels, up to 4 either way, and it is right on 93% of the pictures. Up to 8 pixels, with half as many epochs again: 98%, though still only 72% of the boxes reach an IoU of 0.75. It is learning from examples what a convolution has built in.

## Four numbers

One more thing about this network, and it has nothing to do with how well it was trained. Its last layer has four numbers for a box and five scores for a class. That was the right size for these pictures: every one of them holds exactly one glyph.
