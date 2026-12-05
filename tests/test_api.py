# test_api.py
# PURPOSE: Test the FastAPI endpoints the same way the frontend uses them.
# TestClient sends fake requests straight to our app, so the server
# does NOT need to be running.

import os
import pytest
from fastapi.testclient import TestClient
from backend import main, database, predict

client = TestClient(main.app)


@pytest.fixture
def temporary_diary(tmp_path, monkeypatch):
    # A "fixture" is setup code that runs before a test that asks for it.
    # tmp_path    = a fresh, empty folder pytest creates just for this test
    # monkeypatch = temporarily changes a value, and puts it back afterwards
    # Result: diary tests use a throwaway database, never your real diary.db
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "test_diary.db"))
    database.create_table()


# ---------------- /health ----------------

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["number_of_classes"] == 10


# ---------------- /predict: valid ----------------

def test_predict_with_real_food_photo():
    folder = os.path.join(predict.PROJECT_FOLDER, "data", "food10", "test", "pizza")
    if not os.path.exists(folder):
        pytest.skip("Dataset not downloaded on this computer")   # skip instead of fail

    first_file = sorted(os.listdir(folder))[0]
    with open(os.path.join(folder, first_file), "rb") as f:
        file_bytes = f.read()

    response = client.post("/predict", files={"file": (first_file, file_bytes, "image/jpeg")})
    assert response.status_code == 200
    data = response.json()
    assert len(data["top_predictions"]) == 3
    assert "message" in data
    assert "calories" in data["top_predictions"][0]


# ---------------- /predict: invalid ----------------

def test_predict_rejects_renamed_text_file():
    response = client.post("/predict", files={"file": ("fake.jpg", b"not an image", "image/jpeg")})
    assert response.status_code == 400
    assert "not a valid image" in response.json()["detail"]


def test_predict_rejects_pdf():
    response = client.post("/predict", files={"file": ("report.pdf", b"%PDF-1.4", "application/pdf")})
    assert response.status_code == 400


def test_predict_rejects_file_over_5mb():
    too_big = b"0" * (predict.MAX_FILE_SIZE + 10)
    response = client.post("/predict", files={"file": ("big.jpg", too_big, "image/jpeg")})
    assert response.status_code == 400
    assert "too big" in response.json()["detail"]


def test_predict_without_file():
    # No file at all: FastAPI itself answers 422 ("missing required field")
    response = client.post("/predict")
    assert response.status_code == 422


# ---------------- /diary: full user flow ----------------

def test_diary_flow(temporary_diary):
    # 1) The new, empty diary has no meals
    response = client.get("/diary/today")
    assert response.json()["meals"] == []
    assert response.json()["total_calories"] == 0

    # 2) Add two meals
    assert client.post("/diary", json={"class_name": "pizza"}).status_code == 200
    assert client.post("/diary", json={"class_name": "samosa"}).status_code == 200

    # 3) Today's total must be pizza + samosa calories from calories.csv
    response = client.get("/diary/today")
    data = response.json()
    expected_total = (predict.calorie_table["pizza"]["calories"]
                      + predict.calorie_table["samosa"]["calories"])
    assert len(data["meals"]) == 2
    assert data["total_calories"] == expected_total


def test_diary_rejects_unknown_food(temporary_diary):
    response = client.post("/diary", json={"class_name": "sushi"})
    assert response.status_code == 400


def test_diary_requires_class_name(temporary_diary):
    response = client.post("/diary", json={})
    assert response.status_code == 422