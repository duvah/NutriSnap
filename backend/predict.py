# predict.py
# PURPOSE: Everything needed to turn an uploaded photo into a result:
#   1. Check the file is a real JPG/PNG under 5 MB (validation)
#   2. Run the MobileNetV2 model on it
#   3. Return the top-3 foods with confidence, calories, a "Not sure" flag
#      and a fun fact (only when the model is confident)

import os
import io          # lets us treat bytes in memory as if they were a file
import csv
import json
import numpy as np
from PIL import Image
from tensorflow import keras

# ---------------- FILE LOCATIONS ----------------
# This file lives in backend/, so the project folder is one level up
BACKEND_FOLDER = os.path.dirname(os.path.abspath(__file__))
PROJECT_FOLDER = os.path.dirname(BACKEND_FOLDER)

MODEL_PATH = os.path.join(PROJECT_FOLDER, "model", "nutrisnap_model.keras")
CLASS_NAMES_PATH = os.path.join(PROJECT_FOLDER, "model", "class_names.json")
SETTINGS_PATH = os.path.join(PROJECT_FOLDER, "model", "settings.json")
CALORIES_PATH = os.path.join(PROJECT_FOLDER, "data", "calories.csv")
FUN_FACTS_PATH = os.path.join(PROJECT_FOLDER, "data", "fun_facts.csv")

# ---------------- UPLOAD RULES ----------------
MAX_FILE_SIZE = 5 * 1024 * 1024               # 5 MB in bytes (1 MB = 1024 * 1024 bytes)
ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png"]
ALLOWED_FORMATS = ["JPEG", "PNG"]             # what the file REALLY is inside
IMAGE_SIZE = (224, 224)                       # the size the model was trained on

# ---------------- LOAD EVERYTHING ONCE ----------------
# This code runs ONE time, when the server starts - not on every request.
# Loading a model takes a few seconds, so doing it per request would be slow.
print("Loading NutriSnap model... (this takes a few seconds)")
model = keras.models.load_model(MODEL_PATH)

with open(CLASS_NAMES_PATH) as f:
    CLASS_NAMES = json.load(f)                # e.g. ["chicken_curry", "chocolate_cake", ...]

with open(SETTINGS_PATH) as f:
    settings = json.load(f)
CONFIDENCE_THRESHOLD = settings["confidence_threshold"]   # 0.6, chosen in 04_evaluation

# Read calories.csv into a dictionary: class name -> its calorie information
calorie_table = {}
with open(CALORIES_PATH, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)    # reads each row as a dictionary, using the header names
    for row in reader:
        calorie_table[row["class_name"]] = {
            "calories": float(row["approx_calories"]),
            "serving": row["serving_description"],
            "source": row["source"],
        }

# Read fun_facts.csv into a dictionary: class name -> its fun fact information
fun_fact_table = {}
with open(FUN_FACTS_PATH, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        fun_fact_table[row["class_name"]] = {
            "fun_fact": row["fun_fact"],
            "nutrition_note": row["nutrition_note"],
            "source": row["source"],
        }
print("Model loaded. Classes:", len(CLASS_NAMES), "| Threshold:", CONFIDENCE_THRESHOLD)


def make_display_name(class_name):
    # "spaghetti_bolognese" -> "Spaghetti Bolognese" (nicer to show users)
    return class_name.replace("_", " ").title()


def validate_image(file_name, file_bytes):
    # Checks the upload. Returns the opened image if it is OK.
    # If something is wrong, it raises a ValueError with a friendly message.

    # Check 1: the file name must end in .jpg, .jpeg or .png
    if file_name is None:
        file_name = ""
    extension = os.path.splitext(file_name.lower())[1]   # "Pizza.JPG" -> ".jpg"
    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Please upload a JPG or PNG image.")

    # Check 2: the file must not be empty
    if len(file_bytes) == 0:
        raise ValueError("The file is empty. Please choose another photo.")

    # Check 3: the file must be 5 MB or smaller
    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError("The file is too big. Please upload an image under 5 MB.")

    # Check 4: the file must REALLY be an image (not a renamed text/PDF file)
    try:
        image = Image.open(io.BytesIO(file_bytes))
        image.verify()                                  # checks the file structure
        image = Image.open(io.BytesIO(file_bytes))      # must reopen after verify()
        image.load()                                    # actually decode all the pixels
    except Exception:
        raise ValueError("This file is not a valid image. It may be corrupt or renamed.")

    # Check 5: inside, it must be JPEG or PNG (not e.g. a GIF renamed to .jpg)
    if image.format not in ALLOWED_FORMATS:
        raise ValueError("Please upload a JPG or PNG image.")

    return image


def predict_food(image):
    # Runs the model on one image and builds the result dictionary.

    # Prepare the image exactly like during training:
    # 3 colour channels, 224 x 224 pixels, values 0-255
    # (the model rescales to -1..1 itself, because Rescaling is inside the model)
    image = image.convert("RGB")
    image = image.resize(IMAGE_SIZE, Image.BILINEAR)   # BILINEAR = same resizing Keras used
    pixels = np.array(image, dtype="float32")          # shape (224, 224, 3)

    # The model expects a BATCH of images, so wrap our one image: shape (1, 224, 224, 3)
    batch = np.expand_dims(pixels, axis=0)

    # [0] takes the result for our first (and only) image: 10 probabilities
    probabilities = model.predict(batch, verbose=0)[0]

    # argsort gives the positions sorted from LOWEST to HIGHEST probability.
    # [::-1] reverses the list, so the highest comes first.
    sorted_positions = np.argsort(probabilities)[::-1]

    top_predictions = []
    for position in sorted_positions[:3]:              # only the top 3
        class_name = CLASS_NAMES[position]
        info = calorie_table[class_name]
        top_predictions.append({
            "class_name": class_name,
            "display_name": make_display_name(class_name),
            # float() turns NumPy's number type into a normal Python number,
            # because JSON cannot send NumPy numbers
            "confidence": round(float(probabilities[position]) * 100, 1),
            "calories": info["calories"],
            "serving": info["serving"],
            "source": info["source"],
        })

    best = top_predictions[0]
    is_confident = best["confidence"] >= CONFIDENCE_THRESHOLD * 100

    if is_confident:
        message = "This looks like " + best["display_name"] + "."
        fun_fact = fun_fact_table[best["class_name"]]   # only show a fact when we are sure
    else:
        message = "Hmm, I can't tell. Try a clearer photo of just one dish!"
        fun_fact = None                                  # None means "no fun fact"

    return {
        "is_confident": is_confident,
        "message": message,
        "threshold_percent": CONFIDENCE_THRESHOLD * 100,
        "top_predictions": top_predictions,
        "fun_fact": fun_fact,
    }