## The colours two lamps can make

You chose two of the wall's readings, and the third came with them: $t = {{ t | num }}$ in {{ ch_t }} was not yours to choose. There are two dimmers, so two numbers are free, and the camera reads three.

Ask for the same {{ ch_1 }} and {{ ch_2 }} with one more unit of {{ ch_t }}:

$$
w' = {{ w_off | tex }}
$$

The {{ ch_1 }} and {{ ch_2 }} equations have not changed, so they give $a = {{ la | num }}$ and $b = {{ lb | num }}$ again, and those powers make {{ t | num }} in {{ ch_t }}, not {{ (t + 1) | num }}. No setting of the dimmers produces $w'$. It is not in the span of $u$ and $v$.

In checkpoint 2, two arrows in the plane reached every point. Here the vectors have three entries, and two of them reach much less: every combination $a\,u + b\,v$ lies on one flat sheet, the **plane through the origin that holds $u$ and $v$**. The origin is the dark wall, both lamps off. That plane is the span. Colour space has three dimensions and a plane is thin in it, so almost every colour lies off the plane. Only a third lamp, with a colour off the plane, can make the span more than a plane, which is why a screen has three kinds of subpixel and not two.

Two remarks on the powers.

- **They do not add up to 1.** Yours add up to {{ (la + lb) | num }}. "Mixing" suggests shares of a whole, as when two paints fill one pot, but a linear combination puts no condition on its coefficients. When they do add up to 1 and neither is negative, the mix is a **blend**, and it lies on the straight segment from $u$ to $v$: a small part of the plane.
- **A lamp cannot have negative power**, so two real lamps only make the wedge of the plane between the directions of $u$ and $v$. The span is the whole plane, negative coefficients included, as in checkpoint 1.

<!-- page -->

## Where vision meets this

"Which combination of these few known vectors is the vector I measured?" is asked of every pixel in two classic problems.

**Alpha matting.** At the edge of a strand of hair, one pixel sees partly hair and partly the wall behind it. If the hair has the colour $F$, the wall the colour $B$, and the hair covers the share $\alpha$ of the pixel, the camera reads the blend

$$
C = \alpha F + (1 - \alpha) B
$$

Cutting a person out of a photo and pasting them onto another background means finding $\alpha$ for every pixel. With $F$ and $B$ known, this is checkpoint 3 with coefficients that do add up to 1: $C$ must lie on the segment from $B$ to $F$, and the three channels are three equations for the one unknown $\alpha$.

**Stain unmixing.** A pathologist's tissue slide is dyed with two stains, usually haematoxylin (blue-purple, in the cell nuclei) and eosin (pink, in most of the rest). Each stain absorbs light with a colour signature of its own, and after one change of units (from the light that gets through to the **optical density**, its negative logarithm) the absorptions add up:

$$
d = a\,h + b\,e
$$

Here $d$ is the pixel, $h$ and $e$ are the signatures of the two stains, and $a$, $b$ say how much of each stain is at that spot. Solving for them at every pixel turns one photo into two images, one per stain. This is **colour deconvolution**, and it is checkpoint 3 once per pixel.

In both, the measured colour is never exactly on the plane or the segment: there is noise, and the model is a little wrong. Your $t$ was the one reading that made three equations in two unknowns agree. When they do not agree, the question becomes which point of the span is *nearest* to the measurement. That needs lengths and angles, which the dot product brings next, and it ends in least squares.
