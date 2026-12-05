# features.py
# PURPOSE: Turn one image into a list of numbers ("features") for the
# baseline model. Logistic Regression cannot look at a picture directly;
# it needs numbers. We use two simple kinds of numbers:
#   1. The image shrunk to 32x32 pixels  -> 32*32*3 = 3,072 numbers
#   2. A colour histogram (how much of each colour range) -> 16*3 = 48 numbers

import numpy as np          # math on arrays of numbers
from PIL import Image       # opening images

SMALL_SIZE = (32, 32)       # size we shrink every image to
HISTOGRAM_BINS = 16         # split 0-255 into 16 ranges ("bins") per colour


def extract_features(image_path):
    # Open the image. convert("RGB") makes sure it has exactly 3 colour
    # channels (Red, Green, Blue), even if the file was saved differently.
    image = Image.open(image_path).convert("RGB")

    # ---- Part 1: tiny version of the image ----
    small_image = image.resize(SMALL_SIZE)
    pixels = np.array(small_image) / 255.0   # pixel values 0-255 become 0.0-1.0
    pixel_features = pixels.flatten()        # 32x32x3 grid -> one long list of 3,072

    # ---- Part 2: colour histogram ----
    full_pixels = np.array(image)
    histogram_features = []
    for channel in range(3):                  # 0 = Red, 1 = Green, 2 = Blue
        channel_values = full_pixels[:, :, channel]   # all values of this one colour
        # Count how many pixels fall into each of the 16 ranges
        counts, bin_edges = np.histogram(channel_values, bins=HISTOGRAM_BINS, range=(0, 256))
        # Turn counts into fractions (they add up to 1), so big and small
        # images can be compared fairly
        counts = counts / counts.sum()
        histogram_features.extend(counts)     # add these 16 numbers to our list

    # Join both parts into one list of 3,120 numbers
    all_features = np.concatenate([pixel_features, histogram_features])
    return all_features