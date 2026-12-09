## What the decoder is made of

Your function turned 144 answers per picture into a handful of boxes. Every step of it stands for a decision in the design of the detector. The numbers below are from the reference decoder on the sample test, where it scores 0.929, and they show what each decision is worth.

### A cell answers only for itself

"Which output describes which glyph?" had no good answer for a network with six boxes. On a grid it has one: the cell that holds the centre of the glyph. The sigmoid keeps every centre inside the cell that reports it, so each cell has a territory of its own, and the outputs are tied to places in the picture and not to some order of the glyphs.

The number of glyphs stops being special as well. No glyph: every cell says no. Six glyphs: six cells say yes, and twenty would be no different. Keep only the best cell of every picture, which is all a network with one box can offer, and the score is 0.280.

### Centres relative to the cell

A cell never outputs where it is. It says "0.25 of the way down from my top edge", and the decoder adds the row $i$ and the column $j$. That is the only form in which a convolution can give a position. It applies the same weights in every cell, so it can describe what lies around a cell, and it cannot know *which* cell it is: the equivariance you met in `keypoint-heatmaps`, where the soft-argmax supplied the indices. Here the decoder supplies them. Leave them out, and every box lands in the top-left cell: 0.000.

### Sizes on a log scale

A size is $24\,e^{t}$ and not $t$ itself, for three reasons.

- $e^{t}$ is positive whatever $t$ is. Every output of the network is a box, and none is inside out.
- An error in $t$ is an error in proportion: 0.1 too much is a box 10% too wide, whether the glyph is 12 pixels wide or 40. That is how IoU counts as well. Three pixels are nothing on a box of 40 and ruin a box of 12.
- The anchor puts zero in the middle. A glyph of 12 pixels is $t = -0.69$, one of 24 is $0$, one of 48 is $+0.69$: the outputs a network starts out with are already boxes of a sensible size.

Detectors for real photographs keep several anchors in every cell, of different sizes and proportions. A cell then gives one answer per anchor, and the box of each answer is a correction of its anchor, written just as here.

### Duplicates and NMS

The sample has 661 glyphs and 2996 cells with an objectness above one half: more than four cells for every glyph. By the matching rule only one detection can take a glyph, so every other one is a false positive, and it comes with a high score.

- Without NMS the score is 0.728.
- With NMS at an IoU of 0.5 it is 0.929.

Any threshold from 0.1 to 0.5 gives the same score here. At 0.9 nearly all duplicates survive, and the score is 0.752. In these pictures the boxes of two glyphs never overlap, so a low threshold costs nothing. In a crowd it does: NMS cannot tell a duplicate from a neighbour that stands half hidden behind the first, and takes the neighbour away too.

NMS is not learnt. It is a rule applied to the output of the network, and a detector is trained without it.

### What is left

Of the missing 0.07, most is at IoU 0.75: the mAP is 0.966 at 0.5 and 0.893 at 0.75. The cell that holds a centre always had a tight box here, but NMS keeps the box with the highest score, not the best-placed one, and for 38 of the 661 glyphs that was a neighbour's shifted box. Other rules do better on these numbers: ranking by the objectness alone scores 0.950, and keeping only the cells whose objectness beats that of their eight neighbours, as CenterNet does, 0.944. The rest is mainly the glyphs taken for another class, about 2 in 100 here. Each of those costs twice: a glyph of its true class that is never found, and a confident false positive of the other class.

All the numbers were handed to you. In a real detector every one of the 1440 per picture comes out of a network, and something had to teach 144 cells when to say yes.
