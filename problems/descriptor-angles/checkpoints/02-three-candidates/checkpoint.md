---
title: Three candidates
kind: answer
fields: [angle, c3_value, near_dist, best_cos]
label_angle: "The angle between $q$ and $c_1$, in degrees"
label_c3_value: "{% if given == 'distance' %}The dot product $q \cdot c_3${% else %}The Euclidean distance $\lVert q - c_3 \rVert${% endif %}"
label_near_dist: "The Euclidean distance from $q$ to its nearest candidate by distance"
label_best_cos: "The cosine similarity of $q$ and its nearest candidate by cosine"
---
The matcher's index answers the query $q = ({{ q | join(", ") }})$ with three candidates:

- $c_1 = ({{ c1 | join(", ") }})$, the one you have measured;
- $c_2 = ({{ c2 | join(", ") }})$;
- $c_3$, whose entries the index keeps to itself. It reports two numbers about it: its length $\lVert c_3 \rVert = {{ c3_norm }}$ and {% if given == "distance" %}its distance to the query $\lVert q - c_3 \rVert = {{ c3_dist }}${% else %}its dot product with the query $q \cdot c_3 = {{ c3_dot }}${% endif %}.

Four things to find.

1. **The angle** $\theta$ between $q$ and $c_1$, in degrees, with $0^\circ \le \theta \le 180^\circ$: the angle whose cosine is the cosine similarity you found in checkpoint 1.
2. {% if given == "distance" %}**The dot product** $q \cdot c_3$.{% else %}**The Euclidean distance** $\lVert q - c_3 \rVert$.{% endif %} The two reported numbers are enough for it. The squared distance $\lVert q - c_3 \rVert^2$ is the dot product of $q - c_3$ with itself: expand that product.
3. **The nearest candidate by Euclidean distance**, the $c_i$ with the smallest $\lVert q - c_i \rVert$: its distance to $q$.
4. **The nearest candidate by cosine similarity**, the $c_i$ with the largest cosine similarity to $q$, which is the one at the smallest angle from it: its cosine similarity.

## What to submit

The angle in degrees (not radians), {% if given == "distance" %}the dot product $q \cdot c_3${% else %}the distance $\lVert q - c_3 \rVert${% endif %}, the smallest distance and the largest cosine similarity, each in an exact form. No two candidates tie, in either measure.
