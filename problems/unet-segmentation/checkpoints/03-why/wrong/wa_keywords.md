The explanation is about max pooling, the 8×8 bottleneck, receptive fields and spatial resolution. The network without skips has a problem with the "what" and the "where", which matters for thin structures like wires of 1 to 2 pixels compared with the cells of the bottleneck.

Skip connections concatenate encoder features with decoder features. This fuses semantic information and localisation information, the upsampled map and the encoder's map, so the decoder has both the "what" and the "where". Each map knows something and lacks something, and this is related to how far its values have seen and how coarse or fine it is. The skips bypass the bottleneck, so fine detail is preserved and the decoder does not have to do the reconstruction.

The three skips at 64×64, 32×32 and 16×16 have different cell sizes, which is important relative to the width of a wire, so they do not matter equally, and a network with only the 16×16 skip would behave differently on wires because of its cell size.

Pooling less is a trade-off between resolution and receptive field, which is why skips are the better design. In summary, U-Net combines multi-scale features through skip connections and reaches a mean IoU of 0.984.
