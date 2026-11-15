import numpy as np


def solve(pages):
    out = []
    for img in pages:
        ink = (img < 0.5).sum(axis=1)
        rows = ink >= max(4, 0.01 * img.shape[1])
        count, run, gap = 0, 0, 0
        for r in rows:
            if r:
                run += 1
                gap = 0
            else:
                gap += 1
                if gap >= 3:
                    if run >= 5:
                        count += 1
                    run = 0
        if run >= 5:
            count += 1
        out.append(count)
    return np.array(out)
