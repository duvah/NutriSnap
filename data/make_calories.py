# make_calories.py
# PURPOSE: Create the file data/calories.csv.
# It stores approximate calories for each of our 10 food classes.
# Every number comes from USDA FoodData Central (fdc.nal.usda.gov).
# All values are per 100 grams of food, so they are fair to compare.

import csv   # built-in Python tool for writing CSV (spreadsheet-like) files
import os    # built-in Python tool for working with folders and file paths

# The column names. This becomes the first row of the CSV file.
header = ["class_name", "serving_description", "approx_calories", "source"]

# One list per food: [class name, serving size, calories, where the number came from]
rows = [
    ["pizza", "100 g", 268,
     "USDA FDC SR Legacy: Pizza, cheese topping, regular crust, frozen, cooked (NDB 21224)"],
    ["hamburger", "100 g", 297,
     "USDA FDC SR Legacy: Fast foods, hamburger; single, regular patty; plain (FDC 170693)"],
    ["french_fries", "100 g", 312,
     "USDA FDC SR Legacy: Fast foods, potato, french fried in vegetable oil (FDC 170698)"],
    ["samosa", "100 g", 310,
     "USDA FDC FNDDS: Samosa (FDC 2708730)"],
    ["chicken_curry", "100 g", 108,
     "USDA FDC FNDDS: Chicken curry (FDC 2706437); 260 kcal per 240 g cup, converted to 100 g"],
    ["fried_rice", "100 g", 174,
     "USDA FDC SR Legacy: Restaurant, Chinese, fried rice, without meat (FDC 167668)"],
    ["omelette", "100 g", 171,
     "USDA FDC FNDDS: Egg omelet or scrambled egg, made with margarine (FDC 2707199)"],
    ["spaghetti_bolognese", "100 g", 122,
     "USDA FDC SR Legacy: Restaurant spaghetti with meat sauce, Carrabba's Italian Grill (FDC 168086)"],
    ["ice_cream", "100 g", 207,
     "USDA FDC SR Legacy: Ice creams, vanilla (FDC 167575)"],
    ["chocolate_cake", "100 g", 367,
     "USDA FDC SR Legacy: Cake, chocolate, commercially prepared with chocolate frosting (NDB 18096)"],
]

# Work out where to save the file.
# __file__ means "this script". We take the folder it lives in (data/).
this_folder = os.path.dirname(os.path.abspath(__file__))
output_path = os.path.join(this_folder, "calories.csv")

# Open (create) the file for writing ("w" means write).
# newline="" stops Windows from adding blank lines between rows.
with open(output_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)      # a helper that knows how to write CSV rows
    writer.writerow(header)     # write the column names first
    for row in rows:            # go through each food one by one
        writer.writerow(row)    # write that food as one line in the file

# Print a message so we know it worked
print("Saved", len(rows), "foods to", output_path)