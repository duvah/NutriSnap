# app.py  (version 3: Option A + doodles + fun facts)
# PURPOSE: The NutriSnap web page (built with Streamlit).
# It does NOT run the model itself. It sends the photo to our FastAPI backend
# and shows the answer. Run the backend first, then this page.

import os
import random              # to pick a random loading message
import requests            # for sending requests to our backend
import streamlit as st
from doodles import doodle_html   # our own doodle file (frontend/doodles.py)

API_URL = os.environ.get("NUTRISNAP_API_URL", "http://127.0.0.1:8000")
GREEN = "#2E7D32"

# Fun messages shown while the model is thinking
LOADING_MESSAGES = ["Sniffing the pixels...", "Asking the chef...", "Counting the crumbs..."]

st.set_page_config(page_title="NutriSnap", page_icon="🍽️", layout="wide")

# ---------------- CUSTOM STYLING (CSS) ----------------
# @import loads the handwritten "Caveat" font from Google Fonts.
# "!important" makes our font win over Streamlit's default heading font.
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Caveat:wght@600;700&display=swap');
.hand { font-family: 'Caveat', cursive !important; font-weight: 700; margin: 0 0 6px 0; }
.hero { background: #2E7D32; padding: 22px 28px; border-radius: 16px; margin-bottom: 20px;
        display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; }
.hero h1 { font-family: 'Caveat', cursive !important; color: white; font-size: 3.4rem; margin: 0; padding: 0; line-height: 1; }
.hero p { color: #E8F5E9; margin: 6px 0 0 0; font-size: 1.05rem; }
.food-row { display: flex; align-items: center; gap: 12px; margin: 4px 0 8px 0; }
.food-name { font-size: 2.2rem; font-weight: 700; }
.sticky { background: #FFF4C2; border-radius: 6px; padding: 14px 18px; color: #3D3000;
          box-shadow: 0 6px 14px rgba(120, 100, 20, 0.15); transform: rotate(-1deg); margin: 12px 0 18px 0; }
.sticky-title { display: flex; align-items: center; gap: 8px; font-family: 'Caveat', cursive;
                font-size: 1.9rem; font-weight: 700; color: #5C4400; }
.sticky p { margin: 6px 0; }
.small-note { color: #6B7280; font-size: 0.85rem; }
.meal-card { background: white; border: 1px solid #D5E0D2; border-radius: 10px; padding: 10px 12px;
             display: flex; align-items: center; gap: 10px; margin-bottom: 8px; }
</style>
""", unsafe_allow_html=True)

# ---------------- MEMORY BETWEEN CLICKS ----------------
# Streamlit re-runs this whole file on every click.
# st.session_state remembers values between those re-runs.
if "result" not in st.session_state:
    st.session_state.result = None          # the last prediction from the backend
if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0       # changing this number empties the uploader
if "last_file" not in st.session_state:
    st.session_state.last_file = None       # which photo the result belongs to


def reset_app():
    # Called by the "Try another photo" button: forget everything and start fresh
    st.session_state.result = None
    st.session_state.last_file = None
    st.session_state.uploader_key = st.session_state.uploader_key + 1


# ---------------- HEADER BANNER WITH DOODLES ----------------
banner_doodles = (doodle_html("pizza", 56, "#FFFFFF", -12)
                  + doodle_html("hamburger", 56, "#FFFFFF", 6)
                  + doodle_html("french_fries", 56, "#FFFFFF", -4)
                  + doodle_html("sparkle", 28, "#FFFFFF"))
st.markdown('<div class="hero"><div><h1>NutriSnap</h1>'
            '<p>Snap your plate. Know your meal. Upload a photo of one dish to get its name, calories and a fun fact.</p>'
            '</div><div>' + banner_doodles + '</div></div>', unsafe_allow_html=True)

# Two columns side by side: photo on the left, result on the right
left_column, right_column = st.columns(2, gap="large")

# ================= LEFT COLUMN: UPLOAD =================
with left_column:
    st.markdown('<h2 class="hand">1. Upload your photo</h2>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "JPG or PNG, under 5 MB, one dish per photo",
        type=["jpg", "jpeg", "png"],
        key="uploader_" + str(st.session_state.uploader_key),
    )

    if uploaded_file is None:
        # Nothing uploaded yet: show helpful tips in a bordered box
        with st.container(border=True):
            st.markdown("**Tips for the best result**")
            st.markdown("- One dish per photo\n"
                        "- Good, bright lighting\n"
                        "- Take the photo from above or at a slight angle")
            st.markdown("**NutriSnap knows 10 foods:** pizza, hamburger, french fries, samosa, "
                        "chicken curry, fried rice, omelette, spaghetti bolognese, ice cream, chocolate cake.")
    else:
        # If the user picked a NEW photo, forget the old result
        current_file = uploaded_file.name + "_" + str(uploaded_file.size)
        if current_file != st.session_state.last_file:
            st.session_state.result = None
            st.session_state.last_file = current_file

        st.image(uploaded_file, caption="Your photo")

        if st.button("Identify my food", type="primary"):
            response = None
            with st.spinner(random.choice(LOADING_MESSAGES)):   # a random fun loading message
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    response = requests.post(API_URL + "/predict", files=files, timeout=60)
                except requests.exceptions.RequestException:
                    st.error("Cannot reach the NutriSnap server. Please make sure the backend is running.")

            if response is not None:
                if response.status_code == 200:
                    st.session_state.result = response.json()      # save the answer in memory
                elif response.status_code == 400:
                    st.error(response.json()["detail"])             # friendly validation message
                else:
                    st.error("Something went wrong on the server. Please try again.")

# ================= RIGHT COLUMN: RESULT =================
with right_column:
    st.markdown('<h2 class="hand">2. Your result</h2>', unsafe_allow_html=True)
    result = st.session_state.result

    if result is None:
        # Empty state: a doodle plate with a question mark
        st.markdown('<div class="food-row">' + doodle_html("plate_question", 72, "#5B6B5B") +
                    '<span>Your result will appear here after you press <b>Identify my food</b>.</span></div>',
                    unsafe_allow_html=True)
    else:
        best = result["top_predictions"][0]

        # The main result card
        with st.container(border=True):
            if result["is_confident"]:
                st.success("Yum! " + result["message"])
                icon = doodle_html(best["class_name"], 64, GREEN, -8)    # this food's doodle
            else:
                st.warning(result["message"])
                icon = doodle_html("unsure_face", 64, "#8A5A00")         # unsure face doodle

            st.markdown('<div class="food-row">' + icon + '<span class="food-name">' +
                        best["display_name"] + '</span></div>', unsafe_allow_html=True)

            metric_1, metric_2 = st.columns(2)
            metric_1.metric("Confidence", str(best["confidence"]) + " %")
            metric_2.metric("Calories (per 100 g)", str(round(best["calories"])) + " kcal")

        # Fun-fact sticky note (the backend only sends one when it is confident)
        fact = result.get("fun_fact")
        if fact is not None:
            st.markdown('<div class="sticky">'
                        '<div class="sticky-title">' + doodle_html("lightbulb", 28, "#7A5B00") + 'Fun fact!</div>'
                        '<p>' + fact["fun_fact"] + '</p>'
                        '<p><b>Nutrition note:</b> ' + fact["nutrition_note"] + '</p>'
                        '<p class="small-note">Sources: ' + fact["source"] + '</p>'
                        '</div>', unsafe_allow_html=True)

        # Top 3 guesses as progress bars
        st.markdown('<h3 class="hand">Top 3 guesses</h3>', unsafe_allow_html=True)
        food_names = []
        for prediction in result["top_predictions"]:
            food_names.append(prediction["display_name"])
            label = (prediction["display_name"] + "  -  " + str(prediction["confidence"]) + " %  ·  "
                     + str(round(prediction["calories"])) + " kcal / 100 g")
            # st.progress needs a whole number from 0 to 100
            st.progress(int(round(prediction["confidence"])), text=label)

        st.markdown('<p class="small-note">Calorie source: ' + best["source"] + '<br>'
                    'Approximate values per 100 g from USDA FoodData Central. '
                    'NutriSnap cannot measure portion size, and this is not medical advice.</p>',
                    unsafe_allow_html=True)

        # Save to diary
        st.markdown('<h3 class="hand">3. Save to your diary</h3>', unsafe_allow_html=True)
        chosen_food = st.selectbox("Which food was it?", food_names)

        button_1, button_2 = st.columns(2)
        add_clicked = button_1.button("Add to my diary", type="primary")
        button_2.button("Try another photo", on_click=reset_app)

        # Handle the click OUTSIDE the small button column, so messages use the full width
        if add_clicked:
            position = food_names.index(chosen_food)          # which of the 3 was chosen
            class_name = result["top_predictions"][position]["class_name"]
            try:
                diary_response = requests.post(API_URL + "/diary",
                                               json={"class_name": class_name}, timeout=10)
                if diary_response.status_code == 200:
                    st.success("Saved " + chosen_food + " to today's diary!")
                    st.balloons()      # Streamlit's built-in celebration balloons
                else:
                    st.error(diary_response.json()["detail"])
            except requests.exceptions.RequestException:
                st.error("Cannot reach the NutriSnap server to save your meal.")

# ================= SIDEBAR: TODAY'S DIARY =================
# This is at the END of the file on purpose: if a meal was just saved above,
# the diary below already includes it.
with st.sidebar:
    st.markdown('<h2 class="hand">Today\'s diary</h2>', unsafe_allow_html=True)
    try:
        diary = requests.get(API_URL + "/diary/today", timeout=10).json()
        if len(diary["meals"]) == 0:
            st.caption("No meals saved yet today.")
        else:
            st.metric("Total today", str(round(diary["total_calories"])) + " kcal")
            st.caption("Each meal counted as 100 g.")
            for meal in diary["meals"]:
                name = meal["class_name"].replace("_", " ").title()
                time_eaten = meal["eaten_at"][11:16]   # "2026-12-02 13:06:11" -> "13:06"
                st.markdown('<div class="meal-card">' + doodle_html(meal["class_name"], 34, GREEN) +
                            '<div><b>' + name + '</b><br><span class="small-note">' + time_eaten +
                            ' · ' + str(round(meal["calories"])) + ' kcal</span></div></div>',
                            unsafe_allow_html=True)
    except requests.exceptions.RequestException:
        st.caption("Diary unavailable - the backend is not running.")

    st.markdown('<div style="text-align: center; opacity: 0.5; margin-top: 16px">' +
                doodle_html("cutlery", 60, GREEN) + '</div>', unsafe_allow_html=True)
    st.caption("NutriSnap · AI semester project · Food-101 + MobileNetV2")
