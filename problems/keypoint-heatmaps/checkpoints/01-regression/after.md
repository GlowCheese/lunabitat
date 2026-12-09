## What the eight numbers cost

Your network puts at least 85% of the corners within 6 pixels. The reference puts 97% there, with a median error of 2.1 pixels.

Go back one page and look at the plot of your errors. It is a round cloud a few pixels wide. Nothing in it says the network takes one corner for another, or a pen for the card: it knows roughly where every corner is, and no more than roughly.

Three observations about the reference say why. Your network will be much the same, and the sample lets you check.

- **It knows its training pictures four times better than new ones.** On the pictures it was trained on, its median error is half a pixel. On the test pictures it is 2.1 pixels. Trained for twice as many epochs, the first number falls to 0.15 and the second stays where it is.
- **Nine tenths of its weights sit in one layer.** The five convolutions have 390 000 weights between them. The linear layer after the flatten takes 128 features in each of 12 × 12 cells to 256 outputs: 4.7 million weights.
- **Those weights are tied to places.** A convolution uses the same weights at every position, so what it learns from one card holds for a card anywhere: move the card 8 pixels to the right, and the last feature map shows the same pattern one cell further right. The linear layer is the opposite. It has a weight of its own for every feature in every cell. It has to learn what "this feature, in cell (3, 7)" is worth in pixels, and then learn it again for cell (3, 8) from other pictures, because nothing in the layer ties the two together.

<!-- page -->

## Half a picture

One experiment isolates the third point. Train the reference only on the training pictures whose card lies in the left half of the picture, about 500 of them. Then test it on the test cards in the left half and on those in the right half:

- cards on the left: a median error of 2.8 pixels;
- cards on the right: a median error of 25 pixels.

On the right it is not a little worse, it is lost. Answering with the same average card for every picture is 23 pixels off.

Its convolutions respond to a corner on the right exactly as they do to one on the left: that is what sharing weights means. The linear layer was never shown what a response over there is worth, and has no way to work it out.

So this is the cost of asking for eight numbers. The convolutions find the corners wherever they are, and then a layer with a separate weight for every place has to turn "found, in this cell" into coordinates. From 1000 pictures it learns that roughly everywhere and exactly nowhere.

Six pixels was a loose bar. The next checkpoint asks for the same corners and is far less forgiving.
