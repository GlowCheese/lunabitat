---
title: A detector of your own
kind: code
libraries: [torch]
needs: [gpu]
time_budget: 60
mem_mb: 6144
samples: [0]
sample_expected: false
---
The pictures are back. You get 1000 training pictures that hold from none to six glyphs, with the box and the class of every glyph, and 400 test pictures. Nobody hands you raw numbers now: you train the network that puts them out, and return its detections. They are judged as in checkpoint 2, against the same bar.

## Try what you already have

Before you write anything new, see what the network of checkpoint 1 makes of these pictures. Download this checkpoint's sample test: its `.npz` holds the true boxes of its test pictures as `_test_boxes`, `_test_classes` and `_test_image`. Train your checkpoint 1 solution on the first glyph listed for each training picture, leaving out the pictures without a glyph. Then:

1. draw its box on a few test pictures that hold one glyph, and on a few that hold four;
2. count the test pictures where its box has an IoU of at least 0.5 with any of their glyphs, separately for pictures with one glyph and for pictures with more;
3. turn its answers into detections, a row per picture with the probability of its class as the score, and compute the score of the test.

<!-- page -->

If you ran the experiment, you saw something like this. The box has an IoU of 0.5 with some glyph in only one test picture in a dozen or fewer. Even on the pictures with a single glyph it is right only about once in five to seven: most of the pictures it was trained on held several glyphs, and it has learnt to hedge. The score of the test is 0.002.

Look at where the box is when it is wrong. It is not on the wrong glyph: it is *between* the glyphs. A regression that cannot know which of four right answers is wanted settles on their middle, and the middle of four boxes is a box around nothing.

## Teaching the cells

Checkpoint 2 said what the ten numbers of a cell mean. Training turns that around: for every training picture, what should each of its 144 cells have said?

- **The responsible cell.** A glyph whose box has the centre $(x_c, y_c)$ belongs to the cell in row $i = \lfloor y_c / 8 \rfloor$ and column $j = \lfloor x_c / 8 \rfloor$. In these pictures no two glyphs have their centre in the same cell: a box is at least 10 pixels wide and high, and boxes never overlap.
- **What it should say.** An objectness of 1, the centre and the size of the box, and the class. In the terms of checkpoint 2, for a box $w$ wide and $h$ high:

$$\sigma(t_x) = \frac{x_c}{8} - j \qquad \sigma(t_y) = \frac{y_c}{8} - i \qquad t_w = \ln\frac{w}{24} \qquad t_h = \ln\frac{h}{24}$$

- **All the other cells.** An objectness of 0, and that is all. There is no box and no class to compare their other eight numbers with, so nothing is asked of those.

The loss therefore has three parts: the objectness, counted in every cell; the box and the class, counted only in the responsible cells. Which loss functions you use and how you weigh the parts is yours to decide.

## Task

```python
def solve(train_images: np.ndarray, train_boxes: np.ndarray, train_classes: np.ndarray, train_image: np.ndarray, test_images: np.ndarray) -> np.ndarray
```

- `train_images` has shape `(1000, 96, 96)`, dtype `uint8`.
- `train_boxes` has shape `(G, 4)`, dtype `float32`: the boxes `[x1, y1, x2, y2]` of all glyphs of all training pictures, about 3200 of them. `train_classes` has shape `(G,)`: their class ids, `0..4`.
- `train_image` has shape `(G,)`: the index of the training picture each box is in, `0..999`, sorted: the boxes of picture 0 come first. A picture without a glyph has no box.
- `test_images` has shape `(400, 96, 96)`, dtype `uint8`, drawn the same way.
- Train a network inside `solve` and return the detections for the test pictures as one real array of shape `(K, 7)`, a row `[picture, class, score, x1, y1, x2, y2]` each, in any order. A picture may have at most **100** detections; an answer with more in any picture is not scored at all (WA).

numpy and PyTorch (`torch`, without torchvision) are available. Train on `torch.device("cuda")`.

## Judging

As in checkpoint 2: the score of a test is the mean of its mAP at IoU 0.5 and at IoU 0.75, and a test passes when its score is at least **0.85**.

`solve` gets **60 seconds** per test, on the wall clock, for everything: moving the data to the GPU, training, predicting, decoding and NMS. The memory limit is 6 GB of RAM. There are 2 tests, run one after the other in the same process.

The result page shows each test's score in thousandths, rounded down, as in checkpoint 2: 0.947 appears as 947/1000, and the two tests together as, say, 1894/2000.

Training on a GPU is not exactly repeatable: the same code scores about a hundredth differently from one run to the next. Leave yourself a margin.

## Example

The targets of one glyph. Its box is `[30.0, 11.0, 54.0, 23.0]`, so $x_c = 42$, $y_c = 17$, $w = 24$ and $h = 12$.

- The responsible cell is in row $i = \lfloor 17 / 8 \rfloor = 2$ and column $j = \lfloor 42 / 8 \rfloor = 5$.
- $\sigma(t_x)$ should be $42 / 8 - 5 = 0.25$ and $\sigma(t_y)$ should be $17 / 8 - 2 = 0.125$.
- $t_w$ should be $\ln(24 / 24) = 0$ and $t_h$ should be $\ln(12 / 24) = -0.6931$.

## Note

- Your decoder of checkpoint 2 carries over as it is, cut-off and NMS included, if your network puts out the same ten numbers per cell. Keep the cut-off low: a detection you are not sure of costs little, and leaving out one that was right costs a glyph. You are free to choose another head or another encoding: only the detections are judged.
- Encode the training boxes into targets and write them as the raw numbers a perfect network would put out: a large $t_o$, and for each offset the $t$ whose sigmoid it is. Decode those with your decoder of checkpoint 2, which is known to be right, and compare with the boxes you started from. They must come back, up to rounding. It is the cheapest test there is for a swapped row and column in the targets, and it needs no network.
- About 3 cells in 144 are responsible for a glyph, so a network that says "nothing here" in every cell is right nearly everywhere, and its objectness loss looks fine. When a submission scores near zero, look at the parts of the loss one by one, and at how many cells of a training picture come out above one half.
- A cell has to see a whole glyph to say how large it is. After three 2×2 pools with a 3×3 convolution before each, a cell of the 12×12 map sees 22 pixels of the picture. Every further 3×3 convolution at that resolution adds 16, and the largest glyphs are 42 pixels across.
- Build the targets of all training pictures once, as tensors on the GPU, and index your batches out of them.
- The reference takes about 6 seconds per test and scores about 0.95.
- The result page draws the test pictures where you made the most mistakes: true boxes, your true and false positives, and the reference's.
