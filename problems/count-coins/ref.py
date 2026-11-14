from collections import deque

import numpy as np


def component_sizes(mask):
    h, w = mask.shape
    fg = mask.tolist()
    seen = [[False] * w for _ in range(h)]
    sizes = []
    for y in range(h):
        for x in range(w):
            if not fg[y][x] or seen[y][x]:
                continue
            seen[y][x] = True
            queue, n = deque([(y, x)]), 0
            while queue:
                cy, cx = queue.popleft()
                n += 1
                for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                    if 0 <= ny < h and 0 <= nx < w and fg[ny][nx] and not seen[ny][nx]:
                        seen[ny][nx] = True
                        queue.append((ny, nx))
            sizes.append(n)
    return sizes


def solve(images):
    out = []
    for img in images:
        mask = img > 0.55
        out.append(sum(1 for s in component_sizes(mask) if s >= 100))
    return np.array(out)
