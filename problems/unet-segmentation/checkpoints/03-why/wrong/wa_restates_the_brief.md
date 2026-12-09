The network without skips has a problem: pooling serves only one of the two needs of segmentation. The three pools let the bottleneck see the whole scene, so the bottleneck knows what is there. But they make the map small, so the network no longer knows exactly where things are, and the decoder has to draw the wires from a description. It mostly knows there is a wire but not exactly where, so the wires wobble and break.

The exact "where" was never missing from the network though. The first block of the encoder computes it at full resolution before anything is pooled, but that block has no idea what it is looking at. So the bottleneck knows what, and the first block knows where. The skip connection gives the decoder the map of the first block next to the upsampled map, so now the decoder has both the what and the where and can draw the wires correctly.

I think the 64×64 skip matters most for the wires because it has the highest resolution, and the 16×16 skip alone would not be enough because its resolution is lower.

Pooling less is a poor way out, because every pool you drop gives back some of the where but takes away some of the what, and it needs several times the computing.
