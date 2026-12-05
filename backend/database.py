# database.py
# PURPOSE: Save meals to a SQLite database file and read today's meals back.
# SQLite = a whole database stored in ONE file. Nothing extra to install;
# Python has it built in (the "sqlite3" module).

import os
import sqlite3
from datetime import datetime

# The database file: data/diary.db (created automatically the first time)
BACKEND_FOLDER = os.path.dirname(os.path.abspath(__file__))
PROJECT_FOLDER = os.path.dirname(BACKEND_FOLDER)
DB_PATH = os.path.join(PROJECT_FOLDER, "data", "diary.db")


def get_connection():
    # Open a connection to the database file
    return sqlite3.connect(DB_PATH)


def create_table():
    # Create the "meals" table if it does not exist yet.
    # Each meal has: an id number, the food name, its calories, and when it was eaten.
    connection = get_connection()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS meals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_name TEXT NOT NULL,
            calories REAL NOT NULL,
            eaten_at TEXT NOT NULL
        )
    """)
    connection.commit()     # "commit" = actually save the change
    connection.close()


def add_meal(class_name, calories):
    # Save one meal with the current date and time
    eaten_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")   # e.g. "2026-12-01 21:30:05"

    connection = get_connection()
    # The ? marks are placeholders. sqlite3 fills them in safely,
    # which protects against "SQL injection" (people sneaking commands into text)
    cursor = connection.execute(
        "INSERT INTO meals (class_name, calories, eaten_at) VALUES (?, ?, ?)",
        (class_name, calories, eaten_at),
    )
    connection.commit()
    new_id = cursor.lastrowid    # the id number the database gave this new meal
    connection.close()

    return {"id": new_id, "class_name": class_name, "calories": calories, "eaten_at": eaten_at}


def get_today_meals():
    # Return all meals eaten today, plus the total calories
    today = datetime.now().strftime("%Y-%m-%d")    # e.g. "2026-12-01"

    connection = get_connection()
    # LIKE "2026-12-01%" means "starts with today's date"
    rows = connection.execute(
        "SELECT id, class_name, calories, eaten_at FROM meals WHERE eaten_at LIKE ? ORDER BY eaten_at",
        (today + "%",),
    ).fetchall()
    connection.close()

    meals = []
    total_calories = 0
    for row in rows:
        # each row is (id, class_name, calories, eaten_at)
        meals.append({"id": row[0], "class_name": row[1], "calories": row[2], "eaten_at": row[3]})
        total_calories = total_calories + row[2]

    return {"date": today, "meals": meals, "total_calories": total_calories}