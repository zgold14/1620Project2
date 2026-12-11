import sqlite3


def get_recipes_database() -> sqlite3.Connection:
    """
    creates the connection to the database when called
    :return: connection to the database
    """
    conn = sqlite3.connect('recipes.db')
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def create_recipes_database() -> None:
    """
    initializes the database tables
    """
    with get_recipes_database() as conn:
        cur = conn.cursor()
        cur.execute('''CREATE TABLE IF NOT EXISTS recipes (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                    name TEXT NOT NULL, servings INTEGER NOT NULL, time INTEGER, source TEXT)''')

        cur.execute('''CREATE TABLE IF NOT EXISTS ingredients (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                    recipe_id INTEGER NOT NULL, name TEXT NOT NULL, quantity REAL NOT NULL, measurement TEXT NOT NULL,
                    FOREIGN KEY (recipe_id) REFERENCES recipes (id) ON DELETE CASCADE)''')

        cur.execute('''CREATE TABLE IF NOT EXISTS instructions (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                    recipe_id INTEGER NOT NULL, step_number INTEGER NOT NULL, instruction TEXT NOT NULL, 
                    FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE)''')

def add_recipe(recipe_name:str, servings:int, time:int, ingredients:list[tuple[float, str, str]], instructions:list[tuple[int, str]], source:str) -> int:
    """
    adds a recipe to the database
    :param recipe_name: the name of the recipe
    :param servings: the number of servings in the recipe
    :param time: the time the recipe takes
    :param ingredients: a list of tuples containing (quantity of ingredient, measurement, ingredient name)
    :param instructions: a list of tuples containing (step number, instruction)
    :param source: the source of the recipe
    :return: the ID of the recipe that was added to the database
    """
    try:
        with get_recipes_database() as conn:
            cur = conn.cursor()
            cur.execute('''INSERT INTO recipes (name, servings, time, source) values (?, ?, ?, ?)''',
                    (recipe_name, servings, time, source))

            recipe_id = cur.lastrowid

            insert_ingredients_instructions(cur, recipe_id, ingredients, instructions)

            return recipe_id
    finally:
        conn.close()

def insert_ingredients_instructions(cur:sqlite3.Cursor, recipe_id:int, ingredients:list[tuple[float, str, str]], instructions:list[tuple[int, str]]) -> None:
    """
    inserts the ingredients and instructions into the database, connected to the recipe they are associated with
    :param cur: the cursor being passed in
    :param recipe_id: the recipe ID of the recipe
    :param ingredients: a list of tuples containing (quantity of ingredient, measurement, ingredient name)
    :param instructions: a list of tuples containing (step number, instruction)
    """
    for quantity, measurement, ingredient in ingredients:
        cur.execute('''INSERT INTO ingredients (recipe_id, name, quantity, measurement) values (?, ?, ?, ?)''',
                    (recipe_id, ingredient, quantity, measurement))

    for step, instruction in instructions:
        cur.execute('''INSERT INTO instructions (recipe_id, step_number, instruction) values (?, ?, ?)''',
                    (recipe_id, step, instruction))


def get_all_recipes() -> list[tuple[int, str, int, int, str]]:
    """
    gets a list of all recipes in the database
    :return: list of tuples containing (recipe_id, name, servings, time, source)
    """
    try:
        with get_recipes_database() as conn:
            recipes = conn.execute('''SELECT * FROM recipes''').fetchall()
        return recipes
    finally:
        conn.close()


def get_recipe_info(recipe_id:int) -> tuple[str, int, int]:
    """
    gets information for one recipe
    :param recipe_id: the ID of the recipe
    :return: a tuple containing (name, servings, time)
    """
    try:
        with get_recipes_database() as conn:
           recipe_info =  conn.execute('''SELECT name, servings, time FROM recipes WHERE id = ?''',
                                       (recipe_id,)).fetchone()

           return recipe_info
    finally:
        conn.close()

def get_recipe_ingredients(recipe_id:int) -> list[tuple[str, float, str]]:
    """
    gets ingredients for one recipe
    :param recipe_id: the ID of the recipe
    :return: a list of all ingredients, each being a tuple containing (name, quantity, measurement)
    """
    try:
        with get_recipes_database() as conn:
            ingredients_raw = conn.execute('''Select name, quantity, measurement FROM ingredients WHERE recipe_id = ?''',
                                           (recipe_id,)).fetchall()

            return ingredients_raw
    finally:
        conn.close()

def get_recipe_instructions(recipe_id:int) -> list[tuple[int, str]]:
    """
    gets instructions for one recipe
    :param recipe_id: the ID of the recipe
    :return: a list of tuples containing (step number, instruction)
    """
    try:
        with get_recipes_database() as conn:
            instructions = conn.execute('''select step_number, instruction from instructions where recipe_id = ?''', (recipe_id,)).fetchall()

            return instructions
    finally:
        conn.close()

def update_recipe(recipe_id:int, recipe_name:str, servings:int, time:int, ingredients:list, instructions:list, source:str) -> None:
    """
    updates a recipe in the database
    :param recipe_id: the ID of the recipe being updated
    :param recipe_name: the name of the recipe
    :param servings: the number of servings
    :param time: the time in minutes
    :param ingredients: a list of tuples containing (quantity, measurement, ingredient)
    :param instructions: a list of tuples containing (step number, instruction)
    :param source: the source of the recipe
    """
    try:
        with get_recipes_database() as conn:
            cur = conn.cursor()
            cur.execute('''update recipes set name = ?, servings = ?, time = ?, source =? where id = ?''',
                        (recipe_name, servings, time, source, recipe_id))
            cur.execute('''Delete from ingredients where recipe_id = ?''', (recipe_id,))
            cur.execute('''Delete from instructions where recipe_id = ?''', (recipe_id,))

            insert_ingredients_instructions(cur, recipe_id, ingredients, instructions)
    finally:
        conn.close()

def delete_recipe(recipe_id) -> None:
    """
    deletes a recipe from the database
    :param recipe_id: the ID of the recipe to be deleted
    """
    try:
        with get_recipes_database() as conn:
            conn.execute('''delete from recipes where id = ?''', (recipe_id,))

    finally:
        conn.close()


