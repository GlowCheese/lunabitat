---
title: Why it worked
kind: text
---
This checkpoint has no code. You write an explanation, and an AI model grades it against the rubric shown on the submit page.

## What you are explaining

Two networks, trained on the same scenes for the same 60 epochs:

- **Without skips**, the reference of checkpoint 1 with six outputs. Its encoder has three blocks with a 2×2 max pool after each, so the map goes 64 → 32 → 16 → 8. A bottleneck block works at 8×8. Its decoder upsamples and convolves three times, 8 → 16 → 32 → 64.
- **With skips**, the reference of checkpoint 2. It is the same network, except that each block of the decoder also receives the encoder's map of its own size, joined to the upsampled map with `torch.cat`. There are three skips, at 16×16, 32×32 and 64×64.

Every block is two 3×3 convolutions. A wire is 1 to 2 pixels wide, a speck 2 to 4 pixels across, and a disc, square or star 13 to 30.

```
                                         without skips   with skips
mean IoU                                     0.846          0.984
disc                                         0.959          0.993
star                                         0.907          0.992
wire                                         0.687          0.978
speck                                        0.593          0.951
pixels along an outline that are right       87.2%          99.4%
```

## The question

**Why do the skips turn broken wires into whole ones, when nothing else about the network changed?**

Write for someone who has built the network of checkpoint 1 and watched its wires break, but has never seen a skip connection. After reading your answer they should be able to say why it works, not only that it does. A good answer:

- starts from the failure: what the network without skips loses of a wire, and at which step;
- takes the two maps that a block of the decoder now receives and says of each what it knows about the scene, what it does not, and why;
- says what is left for the decoder to do once it has both, compared with before;
- makes a prediction and defends it. Of the three skips, which one do the wires depend on most? What would you expect of a network that keeps only the 16×16 skip? You can test both on checkpoint 2's sample and a measured number is welcome, but the reasoning is what is graded;
- says why the obvious alternative, pooling less, is not as good: what each pool you remove gives back, and what it takes away.

Reason from sizes wherever you can: how many pixels one cell of a map covers, how far one value of a map has seen, how wide a wire is. An answer that says the skips "add information" or "combine features" has not explained anything yet.

## Form

Plain prose in your own words, about 150 to 400 words. No code is needed. The submit page shows the criteria and their points; the result quotes the passage of your answer that earned each one.
