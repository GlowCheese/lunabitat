---
title: Nearest by Distance, Nearest by Angle
subject: linalg
rating: 900
tags: [linear-algebra, matching, features]
similar: [ncc-matching]
skills: [dot-product]
gist: Lengths, distance, cosine similarity and angle of small integer descriptors, then the nearest of three candidates by distance and by cosine.
composer: Fable 5.2
reviewer: Opus 5.5
---
Matching in vision rarely compares pixels. A patch around a keypoint, a face, a whole photograph is first turned into a **descriptor**: a vector of numbers (128 of them for SIFT, 512 for a typical face or CLIP embedding), built so that things which look alike get vectors which are alike. Finding a match is then a question about vectors: of all the descriptors I have stored, which is *nearest* to this one?

"Nearest" needs a ruler, and two are in use everywhere. Both come from the **dot product** of two vectors with $n$ entries, $a \cdot b = a_1 b_1 + \dots + a_n b_n$:

- the **length** (norm) of a vector is $\lVert a \rVert = \sqrt{a \cdot a}$;
- the **Euclidean distance** between two vectors is $\lVert a - b \rVert$, the length of their difference;
- their **cosine similarity** is

$$
\cos\theta = \frac{a \cdot b}{\lVert a \rVert \, \lVert b \rVert}
$$

where $\theta$, between $0^\circ$ and $180^\circ$, is the angle between them.

The descriptors of this problem have 3 or 4 small integer entries, so that pencil and paper are enough. Nothing in it changes at 128 entries.

1. **Checkpoint 1**: a query descriptor and one candidate. You measure the pair.
2. **Checkpoint 2**: the same query and three candidates. You say which of them is nearest.

There is no code to write: each checkpoint is a short form of numbers, and every attempt draws descriptors of its own. The second checkpoint opens once the first is accepted, and a page after each looks back at what the numbers mean.
