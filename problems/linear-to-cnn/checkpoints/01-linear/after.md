## What your weights know

Your classifier is 4010 numbers: for each of the ten classes, one weight per pixel and one bias. It has no hidden layer and no notion of a stroke or a shape, and it gets at least 95% of pictures it has never seen right.

Go back one page and look at the drawings of your weights: column $k$ of your $W$ as a 20×20 picture. This is all a linear classifier knows.

- **Each column is a template.** The score of class $k$ is the picture multiplied by its template pixel by pixel, summed, plus the bias. Ink on a bright pixel raises the score, ink on a dark pixel lowers it.
- **The templates are not average glyphs.** Find the cross: its template is dark in the four places where the arms of a plus would be. The square's has a dark hole in the middle, where the plus, the cross and both arrows put ink and a square never does. Gradient descent did not learn what each glyph looks like, it learnt what tells it from the other nine. Classify by the nearest class mean instead, which is also one template per class, and you get a little over 80%.
- **The templates are blurred.** The glyphs come in different sizes, turned a few degrees, a pixel or so off centre, and one template per class has to be a compromise over all of them. The mistakes that are left, in the hidden test pictures below the templates, are where the compromise is thinnest: glyphs that put their ink on much the same pixels, such as a square and a ring.

So every one of the 4000 weights is tied to one pixel. It says "ink *here* speaks for a plus", and that is worth something only because *here* was the same part of the glyph in all 3000 training pictures.
