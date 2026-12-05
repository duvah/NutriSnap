# make_fun_facts.py
# PURPOSE: Create data/fun_facts.csv - one fun fact and one nutrition note
# for each of our 10 foods, with the sources we checked them against.
# Nutrition numbers come from the same USDA FoodData Central entries as calories.csv.

import csv
import os

header = ["class_name", "fun_fact", "nutrition_note", "source"]

rows = [
    ["pizza",
     "Pizza Margherita is said to be named after Queen Margherita of Savoy, who visited Naples in 1889. "
     "Its tomato, mozzarella and basil match the colours of the Italian flag. Historians still argue about whether the story is true!",
     "100 g of cheese pizza has about 10 g of protein and 12 g of fat.",
     "National Geographic; Wikipedia: Raffaele Esposito; USDA FDC SR Legacy NDB 21224"],
    ["hamburger",
     "The hamburger is named after the city of Hamburg in Germany, not after ham! "
     "Nobody knows for certain who first put a beef patty in a bun.",
     "100 g of a plain fast-food hamburger has about 16.5 g of protein and 12 g of fat.",
     "Wikipedia: Hamburger; Mental Floss; USDA FDC 170693"],
    ["french_fries",
     "France and Belgium both claim to have invented fries, and historians still argue about it. "
     "In both countries they are simply called frites.",
     "100 g of fast-food fries has about 3.4 g of protein, 14.7 g of fat and 3.8 g of fibre.",
     "History.com; Tasting Table; USDA FDC 170698"],
    ["samosa",
     "The word samosa goes back to the Middle Persian word sanbosag, meaning a triangular pastry. "
     "Chefs from Central Asia and the Middle East brought it to South Asia in the 13th or 14th century.",
     "100 g of samosa has about 5 g of protein and 17.5 g of fat, because the pastry is usually deep-fried.",
     "Wikipedia: Samosa; Dawn (2015); USDA FDC 2708730"],
    ["chicken_curry",
     "The English word curry most likely comes from the Tamil word kari, a sauce eaten with rice. "
     "Portuguese travellers wrote it down in the 1500s, and it spread to English from there.",
     "One cup (240 g) of chicken curry has about 16 g of protein and 16 g of fat.",
     "Wikipedia: Curry; MasterClass (Madhur Jaffrey); USDA FDC 2706437"],
    ["fried_rice",
     "Fried rice is a classic way to use up leftovers. Many cooks prefer day-old rice: "
     "it is drier, so the grains stay separate instead of turning mushy.",
     "100 g of restaurant fried rice (without meat) has about 4 g of protein, 3 g of fat and 33 g of carbohydrate.",
     "Chowhound; Food Republic; USDA FDC 167668"],
    ["omelette",
     "The word omelette comes from French and goes all the way back to the Latin lamella, "
     "meaning a small thin plate, because of its flat shape.",
     "100 g of omelette has about 11.6 g of protein and less than 1 g of carbohydrate.",
     "Merriam-Webster (omelet etymology); USDA FDC 2707199"],
    ["spaghetti_bolognese",
     "In Bologna, the city this dish is named after, the meat sauce (ragu) is traditionally "
     "served with flat tagliatelle pasta, not spaghetti!",
     "100 g of restaurant spaghetti with meat sauce has about 6 g of protein and 4 g of fat.",
     "Wikipedia: Bolognese sauce; Britannica; USDA FDC 168086"],
    ["ice_cream",
     "People in ancient Persia worked out how to make and store ice around 550 BCE, long before freezers. "
     "That made some of the world's earliest frozen desserts possible.",
     "100 g of vanilla ice cream has about 21 g of sugar and 11 g of fat.",
     "University of Waikato (2,500-year history of ice cream); USDA FDC 167575"],
    ["chocolate_cake",
     "Cheap cocoa powder only became possible in 1828, when the Van Houten family in the Netherlands "
     "invented a press that squeezes most of the fat out of cocoa. That made chocolate baking far easier.",
     "100 g of frosted chocolate cake has roughly 16 g of fat and 55 g of carbohydrate.",
     "Cornell University Library; Barry Callebaut (Van Houten timeline); USDA FDC SR Legacy NDB 18096"],
]

this_folder = os.path.dirname(os.path.abspath(__file__))
output_path = os.path.join(this_folder, "fun_facts.csv")

with open(output_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)      # csv.writer adds quotes around text that contains commas
    writer.writerow(header)
    for row in rows:
        writer.writerow(row)

print("Saved", len(rows), "fun facts to", output_path)