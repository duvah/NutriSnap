# main.py
# PURPOSE: The FastAPI app with our 4 endpoints:
#   GET  /health       -> is the server running?
#   POST /predict      -> upload a photo, get the top-3 foods back
#   POST /diary        -> save a meal
#   GET  /diary/today  -> today's meals and total calories

import logging
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel

from backend import predict      # our model code (loads the model once, on import)
from backend import database     # our diary code

# Logging: prints useful messages in the terminal. We never log the photo itself.
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("nutrisnap")

app = FastAPI(
    title="NutriSnap API",
    description="Upload a food photo and get the dish, confidence and approximate calories.",
)

# Make sure the diary table exists when the server starts
database.create_table()


# Describes what the frontend must send to POST /diary.
# Pydantic checks this automatically: if class_name is missing,
# FastAPI answers with an error by itself.
class MealEntry(BaseModel):
    class_name: str


@app.get("/health")
def health():
    # A simple check that the server is alive and the model is loaded
    return {"status": "ok", "model_loaded": predict.model is not None,
            "number_of_classes": len(predict.CLASS_NAMES)}


@app.post("/predict")
def predict_endpoint(file: UploadFile = File(...)):
    # File(...) means: a file upload is REQUIRED

    # Read at most 5 MB + 1 byte. If we got MORE than 5 MB, the file is too big,
    # and we never load a huge file fully into memory.
    file_bytes = file.file.read(predict.MAX_FILE_SIZE + 1)

    # Step 1: validate. If invalid, reply with error code 400 ("bad request")
    try:
        image = predict.validate_image(file.filename, file_bytes)
    except ValueError as error:
        logger.warning("Rejected upload: %s", error)
        raise HTTPException(status_code=400, detail=str(error))

    # Step 2: predict. If something unexpected breaks, reply with error 500
    try:
        result = predict.predict_food(image)
    except Exception:
        logger.exception("Prediction failed")
        raise HTTPException(status_code=500, detail="Something went wrong while analysing the photo.")

    return result


@app.post("/diary")
def add_to_diary(entry: MealEntry):
    # Only accept one of our 10 foods
    if entry.class_name not in predict.calorie_table:
        raise HTTPException(status_code=400, detail="Unknown food: " + entry.class_name)

    # The BACKEND looks up the calories (we don't trust a number sent by the browser)
    calories = predict.calorie_table[entry.class_name]["calories"]
    saved_meal = database.add_meal(entry.class_name, calories)
    return {"message": "Meal saved!", "meal": saved_meal}


@app.get("/diary/today")
def diary_today():
    return database.get_today_meals()