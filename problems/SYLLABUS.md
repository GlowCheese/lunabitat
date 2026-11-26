# Syllabus

The topics Lunabitat should cover, in rough learning order, and the one list of skills that problems declare (D-013). Every `skills:` entry in a `problem.md` (or `checkpoint.md`) must be an id listed here: `judge.py verify` fails otherwise. Add a skill here before a problem uses it; rename one only together with every problem that uses it.

`uv run judge/judge.py coverage` shows how many problems train each skill, so a skill with none is a gap waiting for a problem. `uv run judge/judge.py catalog` lists every problem on one line. How problems get written: `problems/AUTHORING.md`.

Format, parsed by `judge/catalog.py`: a topic is a line `## id — Title · tier N` (N is the tier where the topic starts, D-001; a tier-1 problem may still train a later topic's skill when it is a plain numpy implementation); a skill is a line `- id: what it is`. Other lines are free text.

## numpy — NumPy craft · tier 1

The tricks that turn a correct loop into a solution within the time limit.

- broadcasting: pairwise and batched operations by broadcasting instead of Python loops
- shifted-slices: a window operation as a sum (or stack) of shifted slices of the whole image
- sliding-windows: window views (`sliding_window_view`, strides) for window reductions
- scatter-add: grouping and counting with `bincount`, `np.add.at`, `ufunc.at`
- fancy-indexing: gathering many values at once with index arrays
- lookup-table: a per-value table applied as `lut[image]`
- vector-branches: per-element case analysis with `np.where` and `np.select`
- dtype-care: integer overflow, exact integer rounding, keeping the input dtype

## pixels — Pixels, colour and intensity · tier 1

- luma: RGB to grey with perceptual channel weights
- hsv: hue, saturation and value; hue as an angle on a circle
- histogram: counting pixel values into bins
- histogram-cdf: the cumulative histogram as an intensity mapping (equalization, matching)
- intensity-stretch: min–max and percentile stretches, clipping
- demosaicing: rebuilding RGB from a colour filter array
- gamma: gamma encoding, linear versus sRGB values
- white-balance: grey-world and other colour-constancy corrections

## filtering — Linear filtering · tier 1

- cross-correlation: sliding a kernel without flipping it; correlation versus convolution
- border-handling: zero, replicate and reflect-101 padding, or windows cut by the image edge
- separable-filter: a 2D kernel applied as two 1D passes
- gaussian-kernel: sampling and normalising a Gaussian, choosing the radius from σ
- integral-image: summed-area tables, any rectangle sum in O(1)
- normalized-convolution: dividing by the filtered mask to renormalise at borders or missing data
- local-statistics: windowed means, variances and covariances
- unsharp-mask: sharpening by adding back the detail a blur removes

## nonlinear — Nonlinear filters and morphology · tier 1

- rank-filter: median and other order statistics over a window
- morphology: erosion, dilation, opening and closing
- bilateral-filter: edge-preserving smoothing with range weights
- distance-transform: distance from each pixel to the nearest background pixel

## edges — Gradients and edges · tier 1

- image-gradient: derivatives by finite differences and Sobel kernels
- laplacian: the second-derivative operator and its zero crossings
- canny: non-maximum suppression along the gradient and hysteresis thresholds

## resampling — Resampling and geometric warps · tier 1

- inverse-mapping: for every output pixel, where it comes from in the input
- pixel-centres: half-pixel centres and the align-corners conventions
- nearest-interpolation: copying the nearest source pixel
- bilinear-interpolation: weighting the four surrounding source pixels
- bicubic-interpolation: cubic kernels over a 4×4 neighbourhood
- affine-transform: 2×3 matrices, composing and inverting them
- image-pyramid: blur-then-subsample reductions and aliasing

## frequency — Frequency domain · tier 1

- fft: the discrete Fourier transform, its frequencies and wrap-around
- convolution-theorem: correlation and convolution as products of spectra
- phase-correlation: translation from the normalised cross-power spectrum
- frequency-filtering: low-, high- and band-pass filters designed in the frequency domain

## segmentation — Thresholding and regions · tier 1

- otsu: Otsu's global threshold
- adaptive-threshold: local thresholds under uneven lighting
- connected-components: labelling blobs with BFS or union-find
- region-stats: per-label areas, boxes and means in one pass
- kmeans: clustering pixels by colour or position
- watershed: splitting touching objects by flooding a distance or gradient map

## shape — Shape description · tier 1

- image-moments: centroid, central moments and orientation
- shape-invariants: features that ignore position, scale and rotation
- contours: boundary tracing and polygon approximation
- convex-hull: the convex hull of a point set or a shape

## features — Local features · tier 1

- structure-tensor: the windowed outer product of gradients
- harris-corners: the Harris corner response
- hough-transform: voting for shapes in a parameter space
- scale-space: blob detection with LoG or DoG across scales
- descriptors: HOG, patch and binary descriptors of a neighbourhood
- feature-matching: nearest-neighbour matching, ratio test, cross-check

## matching — Matching and registration · tier 1

- template-matching: scoring a template at every position (SSD and friends)
- ncc: normalised cross-correlation, invariant to brightness and contrast

## camera — Cameras and projective geometry · tier 1

- pinhole-camera: projecting 3D points through K [R | t]
- homogeneous-coordinates: points and lines with an extra coordinate, projective division
- homography: plane-to-plane mappings
- svd-least-squares: homogeneous least squares as the smallest singular vector
- point-normalization: Hartley normalisation to condition a linear estimate
- lens-distortion: radial and tangential distortion and undistortion
- camera-calibration: intrinsics from views of a known pattern

## fitting — Robust fitting · tier 1

- least-squares: ordinary least squares and the normal equations
- total-least-squares: fitting by perpendicular distances (top eigenvector of the covariance)
- ransac: hypothesise from minimal samples, count inliers, refit

## detection — Detection building blocks · tier 1

- iou: intersection over union of boxes
- nms: greedy non-maximum suppression
- average-precision: precision–recall curves, AP and mAP
- box-encoding: anchors and box-regression targets

## evaluation — Metrics and image quality · tier 1

- confusion-matrix: counting true versus predicted classes
- segmentation-metrics: per-class IoU, mIoU and Dice
- ssim: structural similarity
- focus-measure: one number for how sharp an image is

## pipelines — Classical pipelines · tier 2

Several building blocks chained on noisy synthetic photos, judged by accuracy over a batch.

- foreground-mask: turning a photo into a clean object mask (threshold, smooth, clean up)
- noise-rejection: dropping specks and outliers by size, shape or robust statistics
- projection-profile: row or column sums that reveal layout
- color-segmentation: masks from rules on colour channels
- quad-corners: finding and ordering the corners of a quadrilateral
- perspective-rectification: flattening a photographed plane with a homography
- panorama: stitching photos with features, a homography and blending

## motion — Motion and video · tier 2

- optical-flow: Lucas–Kanade and other flow estimates
- background-subtraction: separating moving objects from a static scene
- tracking: following objects over frames (association, Kalman filter)

## stereo — Two views and 3D · tier 2

- epipolar-geometry: fundamental and essential matrices
- triangulation: 3D points from two calibrated views
- stereo-disparity: block matching along rectified rows

## learning — Learning from data · tier 3

- linear-classifier: logistic and softmax regression trained by gradient descent
- backprop: gradients of a small network by hand
- training-loop: minibatches, learning rate, schedules and seeds
- generalization: validation splits, overfitting, regularisation and augmentation
- pca: principal components, whitening, eigenfaces

## cnn — Convolutional networks · tier 3

- pooling: max and average pooling
- conv-layer: forward and backward of a convolution layer, im2col
- normalization-layers: batch and layer normalisation
- receptive-field: how far a unit sees, and how depth, stride and dilation grow it
- cnn-training: training a small CNN in PyTorch within a compute budget
- transfer-learning: fine-tuning a pretrained backbone

## dense — Dense prediction models · tier 3

- encoder-decoder: U-Net style segmentation networks
- detection-head: predicting boxes and classes from feature maps
- keypoint-heatmaps: locating keypoints as heatmap peaks

## deploy — Small, fast models · tier 3

- quantization: int8 weights and activations
- latency-budget: making a model meet a time limit on the Pi
- distillation: training a small model from a large one

## real-data — Your own photos · tier 4

- dataset-capture: collecting and labelling your own photos (F-004)
- domain-shift: a model trained on one dataset meeting another
