def solve(image):
    return image.cumsum(0).cumsum(1)
