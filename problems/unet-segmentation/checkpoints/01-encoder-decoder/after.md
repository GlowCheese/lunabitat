## Where the mistakes are

Your encoder-decoder names every pixel of scenes it has never seen, and its masks overlap the true ones by 0.93 or more. Before going on, look at what is left.

Go back one page, to the test scenes you got most wrong. The last picture of each row marks your wrong pixels: red when they lie along an outline, yellow anywhere else. If your network is anything like the reference, there is hardly any yellow. Here is where the reference stands on the 819 200 test pixels of the sample test:

- 0.7% of them are wrong, and **95% of the wrong ones lie along an outline**: in the pixels that touch a boundary, one row on either side, where only 8% of all pixels are. 99% are within two pixels of one.
- Away from the outlines it is right 99.96% of the time. Along them it is right 92% of the time.
- The disc reaches an IoU of 0.98, the star 0.92. A star has the most outline for its area, and its points come out rounded.

So the network knows *what* everything is, almost without fail, and it knows *where* each thing is only roughly: to within a pixel or two.

### Why it comes out this way

Both halves of that sentence are the pooling.

Three pools are why a cell of the 8×8 bottleneck sees the whole scene: stars and squares entire, where a convolution at full resolution would see a patch of grey. They are also why that cell stands for a patch of 8×8 pixels. A max pool keeps the strongest response in its window and forgets where in the window it was (`max-pool`). A classifier wants exactly that: in `linear-to-cnn`, forgetting the "where" was the point. A segmentation network needs it back, and the decoder has to redraw the outline through every patch from the numbers that describe it, 256 per cell in the reference. It learns to do that roughly. Corners and points are what it smooths away.

### Why the score lets it pass

A mean IoU counts pixels, and these shapes are mostly inside. A disc of radius 10 has about 310 pixels, 60 of them on its rim: get every one of those wrong and its IoU is still 0.8. A blunt outline costs a blob a few hundredths.

Not everything worth segmenting is a blob.
