## Three lines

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

Go back one page as well, to the test scenes you got most wrong, and set them beside the masks you drew at the start of this checkpoint with the network of checkpoint 1, if you ran it on these scenes. The wires that wobbled and broke are whole. The specks are there, and the stars have their points.

Read the table row by row, not only its first line. Discs gained three hundredths and wires twenty-nine. The last row counts the pixels that touch an outline: without skips one in eight of them is wrong, with skips one in 170.

Apart from those three lines, nothing differs between the two columns: the same encoder with its three pools, the same scenes, the same 60 epochs.

### If you passed another way

Skips are not the only way over this bar, and if you took another you did nothing wrong. On scenes this small, a network without skips that pools only twice passes once it is made wide enough and trained long enough, and so does one that never pools and sees far through dilated convolutions. What those two cost, and where they stop working, is told after the next checkpoint. The next checkpoint is about the reference's way, and its brief repeats everything you need to know about it.

### Before the explanation

You were told what to build, and you have seen that it works. The pages that say why, and show where the same idea sits in the papers, come after one more checkpoint: first you write the explanation yourself.
