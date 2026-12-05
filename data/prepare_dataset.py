# prepare_dataset.py
# PURPOSE:
#   1. Download the Food-101 dataset (about 5 GB) if we don't have it yet.
#   2. Take ONLY our 10 food classes out of the big archive file.
#   3. Sort those images into train/ and test/ folders using the
#      official split lists that come with Food-101.
# We do NOT create the validation set here. That happens in Phase 2.

import os                # for folders and file paths
import shutil            # for copying files
import tarfile           # for opening .tar.gz archive files (like a .zip)
import urllib.request    # for downloading a file from the internet

# ---------------- SETTINGS ----------------

# Our 10 food classes (spelled exactly like the Food-101 folder names)
OUR_CLASSES = [
    "pizza", "hamburger", "french_fries", "samosa", "chicken_curry",
    "fried_rice", "omelette", "spaghetti_bolognese", "ice_cream", "chocolate_cake",
]

# Official download link (ETH Zurich, the creators of Food-101)
DATASET_URL = "http://data.vision.ee.ethz.ch/cvl/food-101.tar.gz"

# Save the big archive in your Downloads folder, NOT inside the project
home_folder = os.path.expanduser("~")    # e.g. C:\Users\YourName
ARCHIVE_PATH = os.path.join(home_folder, "Downloads", "food-101.tar.gz")

# Folders inside our project (this script lives in the data/ folder)
DATA_FOLDER = os.path.dirname(os.path.abspath(__file__))
RAW_FOLDER = os.path.join(DATA_FOLDER, "raw")       # extracted images go here
FINAL_FOLDER = os.path.join(DATA_FOLDER, "food10")  # sorted train/test go here


# ---------------- STEP 1: DOWNLOAD ----------------

def show_progress(block_number, block_size, total_size):
    # Python calls this function again and again while downloading.
    # We use it to print how much has been downloaded so far.
    downloaded = block_number * block_size
    percent = downloaded * 100 // total_size
    # end="\r" makes the next print overwrite this same line
    print("Downloading...", percent, "%", end="\r")


def download_archive():
    # If the file is already there, don't download it again
    if os.path.exists(ARCHIVE_PATH):
        print("Archive already exists, skipping download:", ARCHIVE_PATH)
        return

    print("Downloading Food-101 (about 5 GB). This can take a long time...")

    # Download to a temporary ".part" name first. If the download stops
    # halfway, we won't mistake a broken half-file for the real one.
    temp_path = ARCHIVE_PATH + ".part"
    urllib.request.urlretrieve(DATASET_URL, temp_path, show_progress)

    # The download finished, so give the file its real name
    os.rename(temp_path, ARCHIVE_PATH)
    print("\nDownload finished!")


# ---------------- STEP 2: EXTRACT OUR 10 CLASSES ----------------

def extract_our_classes():
    print("Opening the archive and extracting our 10 classes...")
    print("(This reads the whole 5 GB file, so it takes a few minutes.)")

    count = 0  # counts how many files we have extracted

    # "r:gz" means: open for reading, the file is gzip-compressed
    with tarfile.open(ARCHIVE_PATH, "r:gz") as archive:

        # Look at every item inside the archive, one at a time
        for item in archive:

            # Skip folders. We only want actual files.
            if not item.isfile():
                continue

            # A name looks like: "food-101/images/pizza/1001116.jpg"
            # split("/") breaks it into a list of parts:
            # ["food-101", "images", "pizza", "1001116.jpg"]
            parts = item.name.split("/")

            # Case 1: an image from one of OUR classes
            if len(parts) == 4 and parts[1] == "images" and parts[2] in OUR_CLASSES:
                class_name = parts[2]
                file_name = parts[3]
                destination = os.path.join(RAW_FOLDER, "images", class_name, file_name)

            # Case 2: the official split lists (train.txt and test.txt)
            elif len(parts) == 3 and parts[1] == "meta" and parts[2] in ["train.txt", "test.txt"]:
                destination = os.path.join(RAW_FOLDER, "meta", parts[2])

            # Anything else (the other 91 food classes, etc.): skip it
            else:
                continue

            # Make sure the destination folder exists
            os.makedirs(os.path.dirname(destination), exist_ok=True)

            # Read the file out of the archive and write it to our folder.
            # We build the destination path ourselves, so nothing inside
            # the archive can choose where files get written.
            source_file = archive.extractfile(item)
            with open(destination, "wb") as output_file:   # "wb" = write bytes
                shutil.copyfileobj(source_file, output_file)

            count = count + 1
            if count % 500 == 0:   # print an update every 500 files
                print("Extracted", count, "files so far...")

    print("Extraction finished. Total files extracted:", count)


# ---------------- STEP 3: SORT INTO TRAIN / TEST ----------------

def sort_into_splits():
    print("Sorting images into train/ and test/ folders...")

    # Food-101 gives two lists: train.txt and test.txt.
    # Each line looks like "pizza/1001116" (class/image name, no .jpg).
    for split_name in ["train", "test"]:
        list_path = os.path.join(RAW_FOLDER, "meta", split_name + ".txt")

        with open(list_path, "r") as list_file:
            for line in list_file:
                line = line.strip()           # remove spaces and newline
                if line == "":                # skip empty lines
                    continue

                class_name, image_name = line.split("/")

                # Only keep images from our 10 classes
                if class_name not in OUR_CLASSES:
                    continue

                source = os.path.join(RAW_FOLDER, "images", class_name, image_name + ".jpg")
                target_folder = os.path.join(FINAL_FOLDER, split_name, class_name)
                os.makedirs(target_folder, exist_ok=True)
                shutil.copy(source, target_folder)

    # Print how many images each class has, so we can check the result
    print("\nImages per class:")
    for split_name in ["train", "test"]:
        for class_name in OUR_CLASSES:
            folder = os.path.join(FINAL_FOLDER, split_name, class_name)
            number_of_images = len(os.listdir(folder))
            print(" ", split_name, "-", class_name, ":", number_of_images)


# ---------------- RUN EVERYTHING ----------------

# This line means: only run the steps below if we run this file directly
# (not when another file imports it)
if __name__ == "__main__":
    download_archive()
    extract_our_classes()
    sort_into_splits()
    print("\nAll done! Your images are in:", FINAL_FOLDER)