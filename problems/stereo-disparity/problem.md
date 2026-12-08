---
title: Depth from Two Cameras
tier: 2
rating: 1500
tags: [stereo, matching, pipeline]
similar: [ncc-matching, template-ssd, image-shift]
skills: [stereo-disparity, local-statistics]
gist: Dense disparity map of a rectified stereo pair by block matching, within 1 pixel on 80% of the pixels both cameras see.
composer: Fable 5.2
reviewer: Opus 5.5
tl_factor: 20
samples: [0, 6]
---
Two cameras side by side see the same scene from slightly different places, and that small difference is depth. Robots, cars and phones measure distance this way: find where each point of the left image went in the right image.

The pair is **rectified**: a scene point seen at `left[y, x]` appears on the same row of the right image, $d \ge 0$ pixels further left:

$$
\texttt{left}[y, x] \approx \texttt{right}[y,\ x - d[y, x]]
$$

$d$ is the **disparity** of the left pixel $(y, x)$. Near points move a lot, far points barely: depth is $\text{focal length} \times \text{distance between the cameras} / d$. Compute the disparity of every pixel of the left image.

The scenes are textured surfaces: a far wall, a floor that comes towards the cameras, and panels and discs in front of them. Some surfaces are slanted, so their disparity changes smoothly and is not a whole number. As with real cameras:

- **Noise**: each image has its own sensor noise (standard deviation up to 0.03).
- **Exposure**: the right camera is not set like the left one, and the light is uneven. A point of brightness $v$ in the left image has brightness $\mathrm{gain} \cdot v + \mathrm{offset}$ in the right one, where $\mathrm{gain}$ (between 0.35 and 1.65) and $\mathrm{offset}$ (within ±0.2) vary smoothly across the image, in patches of light and shade from a third of the image to the whole image wide.
- **Occlusion**: just left of a near object, the left camera sees a strip of background that the object hides from the right camera. Those pixels have no match.

## Task

```python
def solve(left: np.ndarray, right: np.ndarray, max_disparity: int) -> np.ndarray
```

- `left` and `right` have the same shape `(H, W)`, values in $[0, 1]$, $32 \le H \le 384$, $48 \le W \le 512$.
- $4 \le \texttt{max\_disparity} \le 64$ and $\texttt{max\_disparity} \le W / 3$. Every true disparity lies in $[0, \texttt{max\_disparity}]$, both ends included.
- Return an `(H, W)` array: the disparity of every pixel of `left` (whole pixels are enough; floats are accepted).

## Judging

A pixel is correct if your disparity is within 1 of the true one (which is a real number). Only pixels that the right camera sees are judged: occluded pixels, and pixels whose match $x - d$ falls left of the right image, are left out, so return anything there.

A test passes if at least 80% of its judged pixels are correct.

## Example

```python
scene = np.random.default_rng(0).uniform(0, 1, (40, 60))
left, right = scene[:, :-5], scene[:, 5:]   # every point sits 5 pixels further left in the right image
solve(left, right, 16)                      # 5 wherever x ≥ 5
```

For $x < 5$ the match is outside the right image, so those columns are not judged.

## Note

One pixel is not enough to recognise a point: dozens of pixels along the row have nearly its brightness. Compare a small window around it instead (**block matching**), and for each pixel keep the disparity whose window differs least. Three things to think about:

- **Speed.** For one disparity $d$, the differences of all pixels at once are a single image, `left[:, d:] − right[:, :W − d]`, and a window cost is a box filter of something computed from it (`box-filter`). That is one pass over the image per disparity, not one per pixel.
- **Exposure.** A sum of squared or absolute differences assumes a point is equally bright in both images. Here it is not, and a wrong window that happens to have the right brightness beats the true match. Inside a small window the exposure change is mostly a constant shift (the window's brightness varies little, so the gain only nudges it), while across the image it changes too much for one correction of the whole picture: which statistic of the differences over the window does a constant not change? (`ssim` uses the same family.)
- **Window size.** A small window follows the noise; a large one blurs across depth edges, so near objects grow fat. Look at the error picture of the samples and find the size that balances the two.
