# NutriSnap 🍽️

**Snap your plate. Know your meal.**

NutriSnap is an AI web app that recognises a dish from a single photo, shows its top-3 predictions with confidence, gives approximate calories (per 100 g, from USDA FoodData Central) and a sourced fun fact, and lets you save meals to a daily diary. If the model is less than 60% confident, it says **"Not sure"** instead of guessing.

> AI semester project · Food-101 (10 classes) · MobileNetV2 transfer learning · FastAPI · Streamlit · SQLite · pytest
> Author: **[Dua Sameen , 547798]** · Course: **[BS AI 25]** 

---

## Results at a glance

Test set: 2,500 unseen images (250 per class), evaluated once.

| Model | Accuracy | Precision (macro) | Recall (macro) | F1 (macro) |
|---|---|---|---|---|
| Baseline: Logistic Regression (32×32 pixels + colour histograms) | 0.230 | 0.233 | 0.230 | 0.231 |
| **Final: MobileNetV2 (transfer learning)** | **0.886** | **0.888** | **0.886** | **0.884** |

- Validation accuracy: baseline 21.9%, MobileNetV2 86.1%.
- "Not sure" threshold **0.6**, tuned on the validation set. On the test set the app answers 90.5% of photos with **92.7%** accuracy on those it answers.
- Weakest class: omelette (F1 0.75). Most confused pair: chocolate cake ↔ ice cream.

Full analysis: `notebooks/04_evaluation.ipynb` and `notebooks/figures/`.

---

## Supported foods (10 classes)

pizza · hamburger · french_fries · samosa · chicken_curry · fried_rice · omelette · spaghetti_bolognese · ice_cream · chocolate_cake

---

## Screenshots

_Add your screenshots to `screenshots/` and they will show here._

| Confident result + fun fact | "Not sure" result | Rejected file | Diary |
|---|---|---|---|
| ![result](screenshots/result.png) | ![not sure](screenshots/not_sure.png) | ![invalid](screenshots/invalid_file.png) | ![diary](screenshots/diary.png) |

### User workflow

1. Upload a JPG or PNG photo of one dish (under 5 MB).
2. Click **Identify my food**.
3. Read the top guess, its confidence, calories per 100 g and the fun fact. Compare the top-3 bars.
4. Optionally choose the correct food and click **Add to my diary**.
5. See today's meals and total calories in the sidebar. Click **Try another photo** to start again.

---

## Project structure

```
NutriSnap/
├── data/
│   ├── make_calories.py        # writes calories.csv (USDA values + sources)
│   ├── make_fun_facts.py       # writes fun_facts.csv (facts + sources)
│   ├── prepare_dataset.py      # downloads Food-101, keeps 10 classes, official train/test split
│   ├── split_validation.py     # moves 20% of train to val (seed 42)
│   ├── calories.csv
│   └── fun_facts.csv
├── notebooks/
│   ├── 01_eda.ipynb            # exploratory data analysis
│   ├── features.py             # baseline features (shared by 02 and 04)
│   ├── 02_baseline.ipynb       # Logistic Regression baseline
│   ├── 03_mobilenet.ipynb      # MobileNetV2 training (Google Colab, GPU)
│   ├── 04_evaluation.ipynb     # threshold tuning, test set, error analysis
│   └── figures/                # all saved plots + model_comparison.csv
├── model/
│   ├── nutrisnap_model.keras   # trained MobileNetV2 (≈22 MB)
│   ├── class_names.json        # label order
│   ├── settings.json           # {"confidence_threshold": 0.6}
│   └── baseline_logreg.joblib  # trained baseline
├── backend/
│   ├── __init__.py
│   ├── predict.py              # validation + inference + calories + fun facts
│   ├── database.py             # SQLite diary
│   └── main.py                 # FastAPI app (4 endpoints)
├── frontend/
│   ├── app.py                  # Streamlit user interface
│   └── doodles.py              # original SVG doodles
├── .streamlit/config.toml      # UI theme
├── tests/
│   ├── test_predict.py         # 13 unit tests
│   └── test_api.py             # 9 API tests
├── pytest.ini
├── requirements.txt
├── .gitignore
└── README.md
```

Not in the repository (rebuilt by scripts or created at runtime): `venv/`, `data/raw/`, `data/food10/`, `food10.zip`, `data/diary.db`.

---

## Setup (Windows, PowerShell)

**Tested with:** Python 3.14.0 and TensorFlow 2.22.0-rc1 (local), TensorFlow 2.21.0 on Google Colab (training). Python 3.13 with stable TensorFlow 2.21 is also supported.

```powershell
git clone [https://github.com/duvah/NutriSnap]
cd NutriSnap
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks the activate script, run this once:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

> The trained model and lookup tables are included in `model/` and `data/`, so you can **run the app right away** (skip to "Run the app"). The steps below are only needed to reproduce the data and experiments.

---

## Reproduce the data (optional, ~7 GB free disk space)

```powershell
python data/make_calories.py
python data/make_fun_facts.py
python data/prepare_dataset.py      # downloads Food-101 (~5 GB) to your Downloads folder
python data/split_validation.py
```

Expected result: `data/food10/` with 600 train / 150 val / 250 test images per class.
(One exact duplicate in `val/hamburger` was removed during EDA, so that folder has 149.)

---

## Reproduce the experiments (optional)

1. **EDA:** open `notebooks/01_eda.ipynb`, select the `venv` kernel, and Run All.
2. **Baseline:** run `notebooks/02_baseline.ipynb` (saves `model/baseline_logreg.joblib`).
3. **MobileNetV2 (Google Colab):**
   - Zip the images: `cd data` then `tar -a -cf ..\food10.zip food10`
   - Upload `food10.zip` to Google Drive in a folder named `NutriSnap`.
   - Open `notebooks/03_mobilenet.ipynb` in Colab, set **Runtime → Change runtime type → T4 GPU**, and run all cells.
   - Download `nutrisnap_model.keras` and `class_names.json` into `model/`.
4. **Evaluation:** run `notebooks/04_evaluation.ipynb` (writes `model/settings.json` and all figures).

Random seed 42 is used for the validation split, shuffling and sampling.

---

## Run the app

Use **two terminals**, both with the venv active, from the project folder.

**Terminal 1: backend**

```powershell
uvicorn backend.main:app
```

Wait for `Application startup complete`. API docs: http://127.0.0.1:8000/docs

**Terminal 2: frontend**

```powershell
streamlit run frontend/app.py
```

Open http://localhost:8501

The frontend reads the backend address from the `NUTRISNAP_API_URL` environment variable (default `http://127.0.0.1:8000`).

---

## API

| Method | Endpoint | Purpose | Responses |
|---|---|---|---|
| GET | `/health` | Server and model status | 200 |
| POST | `/predict` | Upload a photo (form field `file`) → top-3 predictions, confidence, calories, "Not sure" flag, fun fact | 200, 400 (invalid file), 422 (no file), 500 |
| POST | `/diary` | Save a meal: `{"class_name": "pizza"}` (calories are looked up on the server) | 200, 400 (unknown food), 422 |
| GET | `/diary/today` | Today's meals and total calories | 200 |

**Upload validation:** extension must be .jpg/.jpeg/.png · file not empty · max 5 MB · must open and decode as a real image · real format must be JPEG or PNG. Photos are processed in memory and never stored.

---

## Tests

```powershell
pytest -v
```

22 tests: valid JPG/PNG, wrong extension, empty file, file over 5 MB, text file renamed to .jpg, GIF renamed to .jpg, PDF upload, missing file, top-3 format, threshold rule, calorie and fun-fact tables, and the full diary flow (on a temporary database). Results: `test_results.txt`.

---

## Limitations and responsible use

- **Approximate calories only:** values are per 100 g. NutriSnap cannot measure portion size, oil or recipe. **Not medical or dietary advice.**
- **Only 10 foods:** any other food or a non-food photo is still mapped to one of the 10 classes; the 60% "Not sure" rule reduces, but does not remove, wrong answers.
- **One dish per photo:** mixed plates and dark photos are harder.
- **Dataset bias:** Food-101 images are mostly restaurant-style; home-cooked or regional versions may be recognised less accurately.
- **Privacy:** uploaded photos are not saved; the diary stays in a local file (`data/diary.db`).

---

## Acknowledgements and sources

- **Dataset:** L. Bossard, M. Guillaumin, L. Van Gool, *Food-101 – Mining Discriminative Components with Random Forests*, ECCV 2014. https://data.vision.ee.ethz.ch/cvl/datasets_extra/food-101/ (used for non-commercial academic purposes).
- **Model:** M. Sandler et al., *MobileNetV2: Inverted Residuals and Linear Bottlenecks*, CVPR 2018. ImageNet pre-trained weights via Keras Applications.
- **Calories and nutrition notes:** USDA FoodData Central, https://fdc.nal.usda.gov/ (entry IDs listed in `data/calories.csv` and `data/fun_facts.csv`).
- **Fun facts:** sources listed per food in `data/fun_facts.csv` (e.g. Wikipedia, Merriam-Webster, Britannica, History.com, University of Waikato, Cornell University Library).
- **Libraries:** TensorFlow/Keras, scikit-learn, NumPy, pandas, Matplotlib, Pillow, FastAPI, Uvicorn, Pydantic, Streamlit, requests, pytest.
- **Doodles:** original SVG drawings made for this project.

