A skip connection takes the encoder's feature map at some resolution and concatenates it, along the channel axis, with the decoder's upsampled map of the same resolution. So the decoder block at 64×64 receives the 32 channels of the first encoder block next to the 64 upsampled channels, the block at 32×32 receives the 64 channels of the second encoder block, and the block at 16×16 the 128 channels of the third. The convolution that follows has more input channels and learns how to mix the two.

What the skips pass are high-resolution, fine-grained features: edges, thin lines and small dots, computed directly from the pixels. With these available the decoder produces sharp masks. The table shows it: wires go from 0.687 to 0.978, specks from 0.593 to 0.951, and the pixels along an outline from 87.2% to 99.4% right. Discs were already good and gain little.

The 64×64 skip is the most important, because it has the highest resolution and so the finest features. The 16×16 skip alone would be less good, since its features are coarser. Concatenating is also better than adding, because the network can decide for itself how to use each channel.

Pooling less is not as good as skips: the network with skips is far more accurate in the table, and it keeps the same number of pools as before.
