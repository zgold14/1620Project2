import sqlite3
import csv

def get_reference_database() ->sqlite3.Connection:
    """
    creates connection to the reference database
    :return: sqlite3.Connection to the database
    """
    conn = sqlite3.connect('reference.db')
    return conn

def create_ingredient_database() -> None:
    """
    initialises the reference database
    """
    with get_reference_database() as conn:
        cur = conn.cursor()
        cur.execute('''CREATE TABLE IF NOT EXISTS ingredients_ref (id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
                    ingredient TEXT NOT NULL UNIQUE,g_per_metric_cup FLOAT NOT NULL DEFAULT 0, 
                    g_per_tablespoon_15 FLOAT NOT NULL DEFAULT 0, g_per_teaspoon_5 FLOAT NOT NULL DEFAULT 0)''')

def load_ingredient_database() -> None:
    """
    adds all ingredients from the CSV file into the database
    """
    with get_reference_database() as conn:
        with open('cookbook-ingredient-weights.csv', newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            rows = [(row['ingredient'], row['g_per_metric_cup'], row['g_per_tablespoon_15'], row['g_per_teaspoon_5']) for row in reader]

        conn.executemany('''INSERT INTO ingredients_ref (ingredient, g_per_metric_cup,
                                g_per_tablespoon_15, g_per_teaspoon_5) VALUES (?, ?, ?, ?)''', rows)

def get_all_ingredients() -> list:
    """
    gets all ingredients from the reference database
    :return: a list containing all ingredients (names)
    """
    try:
        with get_reference_database() as conn:
            ingredients_reference = conn.execute('''SELECT ingredient FROM ingredients_ref ORDER BY ingredient''').fetchall()
            ingredients = [ing[0] for ing in ingredients_reference]
            return ingredients
    finally:
        conn.close()

def get_ingredient_weights(ingredient: str) -> tuple[float, float, float]:
    """
    gets the weight conversions associated with the ingredient
    :param ingredient: the name of the ingredient
    :return: a tuple containing the weight conversions
    """
    try:
        with get_reference_database() as conn:
            measurements = conn.execute('''SELECT g_per_metric_cup, g_per_tablespoon_15, g_per_teaspoon_5 FROM ingredients_ref WHERE ingredient = ?''', (ingredient,)).fetchone()
            return measurements
    finally:
        conn.close()