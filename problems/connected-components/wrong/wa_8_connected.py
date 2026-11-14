from collections import deque

import numpy as np


def solve(mask):
    h, w = mask.shape
    fg = mask.tolist()
    labels = [[0] * w for _ in range(h)]
    current = 0
    for y in range(h):
        row = fg[y]
        for x in range(w):
            if not row[x] or labels[y][x]:
                continue
            current += 1
            labels[y][x] = current
            queue = deque([(y, x)])
            while queue:
                cy, cx = queue.popleft()
                for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1), (cy - 1, cx - 1), (cy - 1, cx + 1), (cy + 1, cx - 1), (cy + 1, cx + 1)):
                    if 0 <= ny < h and 0 <= nx < w and fg[ny][nx] and not labels[ny][nx]:
                        labels[ny][nx] = current
                        queue.append((ny, nx))
    return np.array(labels, dtype=np.int32)
