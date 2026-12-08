---
title: Count the Lines of Text
tier: 2
rating: 1300
libraries: [opencv]
tags: [pipeline, documents, projection]
similar: [count-coins, rectangle-sums]
skills: [projection-profile, noise-rejection]
gist: Count the text lines on noisy synthetic page scans.
composer: Opus 5.5
samples: [0]
---
Before an OCR engine reads a page, the layout step splits it into lines. Do the first part: count the lines of text on each scanned page.

Pages are light with dark text. Each line is a row of "words" (dark blobs of the same height with gaps between them) of varying length; line height and spacing vary between pages and a little within a page. The scan adds noise, stray dark specks, uneven brightness, and the page may be rotated by up to half a degree.

## Task

```python
def solve(pages: np.ndarray) -> np.ndarray
```

- `pages` has shape `(B, H, W)`, values in $[0, 1]$, $1 \le B \le 30$, $300 \le H \le 800$, $200 \le W \le 600$.
- Return a `(B,)` integer array: the number of text lines on each page (2 to 30).

## Judging

A test passes if the count is exact on at least 95% of its pages.

## Note

The **horizontal projection profile**, the amount of ink in each row, has a bump for every line and a gap between lines. Count the bumps, but think about what a single speck or a short last line does to it.
