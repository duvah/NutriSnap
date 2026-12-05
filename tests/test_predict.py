# test_predict.py
# PURPOSE: Test backend/predict.py directly: file validation, preprocessing,
# model inference, the calorie table and the fun facts.
# Every function whose name starts with "test_" is one test. pytest finds them automatically.

import io
import pytest
from PIL import Image
from backend import predict


def make_image_bytes(image_format="JPEG"):
    # Create a small fake photo IN MEMORY (no file needed): a plain orange square.
    # Returns its bytes, exactly like an uploaded file.
    image = Image.new("RGB", (300, 300), color=(200, 120, 60))
    buffer = io.BytesIO()                  # a "file" that lives in memory
    image.save(buffer, format=image_format)
    return buffer.getvalue()


# ---------------- VALID INPUTS ----------------

def test_valid_jpg_is_accepted():
    image = predict.validate_image("food.jpg", make_image_bytes("JPEG"))
    assert image.format == "JPEG"          # "assert" = this MUST be true, or the test fails


def test_valid_png_is_accepted():
    image = predict.validate_image("food.png", make_image_bytes("PNG"))
    assert image.format == "PNG"


# ---------------- INVALID INPUTS ----------------
# "with pytest.raises(ValueError):" means: the code inside MUST raise a ValueError.
# If it does NOT (i.e. it wrongly accepts the bad file), the test fails.

def test_wrong_extension_is_rejected():
    with pytest.raises(ValueError):
        predict.validate_image("notes.txt", b"hello")


def test_empty_file_is_rejected():
    with pytest.raises(ValueError):
        predict.validate_image("empty.jpg", b"")


def test_file_over_5mb_is_rejected():
    too_big = b"0" * (predict.MAX_FILE_SIZE + 1)      # 1 byte more than 5 MB
    with pytest.raises(ValueError):
        predict.validate_image("big.jpg", too_big)


def test_text_file_renamed_to_jpg_is_rejected():
    with pytest.raises(ValueError):
        predict.validate_image("fake.jpg", b"this is not really an image")


def test_gif_renamed_to_jpg_is_rejected():
    # A real image, but the wrong format inside (GIF pretending to be JPG)
    with pytest.raises(ValueError):
        predict.validate_image("sneaky.jpg", make_image_bytes("GIF"))


# ---------------- MODEL INFERENCE ----------------

def test_prediction_returns_top_3_sorted():
    image = Image.open(io.BytesIO(make_image_bytes()))
    result = predict.predict_food(image)

    top = result["top_predictions"]
    assert len(top) == 3                                   # exactly 3 guesses
    assert top[0]["confidence"] >= top[1]["confidence"]    # sorted, highest first
    assert top[1]["confidence"] >= top[2]["confidence"]
    for guess in top:
        assert guess["class_name"] in predict.CLASS_NAMES  # a real class, not made up
        assert 0 <= guess["confidence"] <= 100             # a valid percentage


def test_not_sure_flag_follows_threshold():
    # Edge case: a plain orange square is not food, so the model is probably unsure.
    # Whatever it predicts, the flag must match the threshold rule.
    image = Image.open(io.BytesIO(make_image_bytes()))
    result = predict.predict_food(image)
    best_confidence = result["top_predictions"][0]["confidence"]
    expected = best_confidence >= predict.CONFIDENCE_THRESHOLD * 100
    assert result["is_confident"] == expected


# ---------------- DATA / HELPERS ----------------

def test_every_class_has_calories():
    for class_name in predict.CLASS_NAMES:
        assert class_name in predict.calorie_table
        assert predict.calorie_table[class_name]["calories"] > 0


def test_display_name():
    assert predict.make_display_name("spaghetti_bolognese") == "Spaghetti Bolognese"


# ---------------- FUN FACTS ----------------

def test_every_class_has_a_fun_fact():
    for class_name in predict.CLASS_NAMES:
        assert class_name in predict.fun_fact_table
        assert len(predict.fun_fact_table[class_name]["fun_fact"]) > 0
        assert len(predict.fun_fact_table[class_name]["source"]) > 0   # every fact has a source


def test_fun_fact_only_when_confident():
    image = Image.open(io.BytesIO(make_image_bytes()))
    result = predict.predict_food(image)
    if result["is_confident"]:
        assert result["fun_fact"] is not None
    else:
        assert result["fun_fact"] is None     # never teach a fact about a food we're unsure of
