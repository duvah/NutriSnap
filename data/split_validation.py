# split_validation.py
# PURPOSE: Create a validation set by MOVING 20% of each class's training
# images from data/food10/train/ into data/food10/val/.
# Result per class: 600 train, 150 validation (test stays at 250).
# The test set is not touched at all.

import os        # for folders and file paths
import random    # for shuffling the list of images
import shutil    # for moving files

# Our 10 food classes
OUR_CLASSES = [
    "pizza", "hamburger", "french_fries", "samosa", "chicken_curry",
    "fried_rice", "omelette", "spaghetti_bolognese", "ice_cream", "chocolate_cake",
]

VAL_FRACTION = 0.2   # 20% of the training images go to validation

# A "seed" makes the random shuffle the same every time we run it.
# That way, anyone who reruns this gets exactly the same split (reproducible).
random.seed(42)

# Folder paths (this script lives in the data/ folder)
DATA_FOLDER = os.path.dirname(os.path.abspath(__file__))
TRAIN_FOLDER = os.path.join(DATA_FOLDER, "food10", "train")
VAL_FOLDER = os.path.join(DATA_FOLDER, "food10", "val")


def make_validation_split():
    # Safety check: if val/ already exists, we already did this.
    # Running it twice would move ANOTHER 20% out of train, so we stop.
    if os.path.exists(VAL_FOLDER):
        print("Validation folder already exists. Nothing to do.")
        return

    for class_name in OUR_CLASSES:
        train_class_folder = os.path.join(TRAIN_FOLDER, class_name)
        val_class_folder = os.path.join(VAL_FOLDER, class_name)
        os.makedirs(val_class_folder, exist_ok=True)

        # Get the list of image file names for this class
        file_names = os.listdir(train_class_folder)

        # Sort first so every computer starts with the same order,
        # then shuffle randomly (the same way every time, thanks to the seed)
        file_names.sort()
        random.shuffle(file_names)

        # How many images go to validation? 20% of 750 = 150
        number_for_val = int(len(file_names) * VAL_FRACTION)

        # Take the first 150 names from the shuffled list.
        # [:number_for_val] means "from the start, up to (not including) 150"
        val_files = file_names[:number_for_val]

        # Move each chosen image from train/ to val/
        for file_name in val_files:
            source = os.path.join(train_class_folder, file_name)
            destination = os.path.join(val_class_folder, file_name)
            shutil.move(source, destination)

        # Count what is left, to check
        train_left = len(os.listdir(train_class_folder))
        print(class_name, "-> train:", train_left, " val:", len(val_files))

    print("Validation split done!")


if __name__ == "__main__":
    make_validation_split()