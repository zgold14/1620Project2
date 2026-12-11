
from PyQt6.QtWidgets import QMainWindow, QTableWidgetItem, QListWidgetItem
from PyQt6.QtCore import Qt

import reference_database_management
from gui import *
import recipes_database_management


class Logic(QMainWindow, Ui_RecipesApp):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.stackedWidget.setCurrentIndex(0)
        self.reset_recipes_pages()
        self.ingredient_options_init()

        self.add_new_recipe_button.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(1))
        self.add_ingredient_button.clicked.connect(lambda: self.add_ingredient_to_table(self.current_ingredient_row))
        self.add_instruction_button.clicked.connect(lambda: self.add_instruction_to_table(self.current_instruction_row))
        self.add_recipe_button.clicked.connect(lambda: self.add_new_recipe(self.current_recipe_id))
        self.recipes_list_view.itemClicked.connect(lambda: self.show_recipe_stats(self.recipes_list_view.currentItem()))
        self.edit_recipe_view_button.clicked.connect(lambda: self.edit_recipe_setup(self.recipes_list_view.currentItem()))
        self.current_recipe_id = None
        self.menu = set()
        self.menu_ingredients = {}
        self.add_to_menu_button.clicked.connect(lambda: (self.menu.add(self.recipes_menu_combobox.currentData(),),self.load_menu()))
        self.edit_ingredient_button.clicked.connect(lambda: self.update_ingredient(self.ingredients_table.currentRow()))
        self.current_ingredient_row = None
        self.delete_recipe_view_button.clicked.connect(lambda: self.delete_recipe(self.recipes_list_view.currentItem()))
        self.back_button.clicked.connect(lambda: (self.stackedWidget.setCurrentIndex(0), self.reset_recipes_pages()))
        self.delete_ingredient_button.clicked.connect(lambda: self.ingredients_table.removeRow(self.ingredients_table.currentRow()))
        self.delete_instruction_button.clicked.connect(lambda: self.delete_instruction(self.instructions_table.currentRow()))
        self.edit_instruction_button.clicked.connect(lambda: self.update_instruction(self.instructions_table.currentRow()))
        self.current_instruction_row = None
        self.servings_spinbox.valueChanged.connect(lambda: self.create_groceries_table())
        self.delete_from_menu_button.clicked.connect(lambda: self.remove_recipe_from_menu(self.menu_list.currentItem()))

        completer = self.ingredient_name_input.completer()
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer.setFilterMode(Qt.MatchFlag.MatchContains)

    def add_ingredient_to_table(self, row:int|None=None) -> None:
        """
        adds an ingredient to the ingredients table
        if a row is given then it puts it in that row number (to edit the ingredient in that row)
        :param row: the row number in the ingredients table
        """
        quantity = self.enter_quantity_input.value()
        unit = self.measurement_drop_down.currentText()
        ingredient = self.ingredient_name_input.currentText()


        if ingredient not in reference_database_management.get_all_ingredients():
            self.ingredient_error_message.setText('Please select ingredient from the list')
        else:
            self.ingredient_error_message.setText('')
            if row is None:
                row = self.ingredients_table.rowCount()
                self.ingredients_table.insertRow(row)

            self.ingredients_table.setItem(row, 0, QTableWidgetItem(str(quantity)))
            self.ingredients_table.setItem(row, 1, QTableWidgetItem(unit))
            self.ingredients_table.setItem(row, 2, QTableWidgetItem(ingredient))

            self.enter_quantity_input.setValue(1)
            self.ingredient_name_input.setCurrentIndex(-1)
            self.enter_quantity_input.setFocus()

            self.current_ingredient_row = None

    def add_instruction_to_table(self, row:int|None=None) -> None:
        """
        adds an instruction to the instructions table
        if a row is given, it edits the instruction in that row
        :param row: the row number in the instructions table
        """
        instruction = self.instructions_input.toPlainText().strip()

        if row is None:
            row = self.instructions_table.rowCount()
            self.instructions_table.insertRow(row)

        if instruction != "":
            self.instructions_table.setItem(row, 0, QTableWidgetItem(f'{row + 1}.'))
            self.instructions_table.setItem(row, 1, QTableWidgetItem(instruction))

            self.instructions_input.setPlainText('')
            self.current_instruction_row = None
        else:
            self.instructions_input.setPlainText('')
            self.current_instruction_row = row

    def get_ingredients_from_table(self) -> list:
        """
        a function to grab all the ingredients from the ingredients table
        :return: a list of ingredients and their quantity and measurement
        """

        ingredients = []
        for row in range(self.ingredients_table.rowCount()):
            quantity = float(self.ingredients_table.item(row, 0).text())
            measurement = self.ingredients_table.item(row, 1).text()
            ingredient = self.ingredients_table.item(row, 2).text()
            ingredients.append((quantity, measurement, ingredient))
        return ingredients

    def get_instructions_from_table(self) -> list:
        """
        a function to grab all the instructions from the instructions table
        :return: a list of the instructions and their step number
        """
        instructions = []
        for row in range(self.instructions_table.rowCount()):
            step_number = row + 1
            instruction = self.instructions_table.item(row, 1).text()
            instructions.append((step_number, instruction))
        return instructions

    def reset_recipes_pages(self) -> None:
        """
        resets all inputs in the recipes pages
        includes reloading the recipes list in the view and the combo box of all recipes in the menu
        """
        self.recipe_name_input.clear()
        self.servings_input.setValue(0)
        self.time_hr_input.setValue(0)
        self.time_min_input.setValue(0)
        self.ingredients_table.clear()
        self.ingredients_table.setRowCount(0)
        self.instructions_table.clear()
        self.instructions_table.setRowCount(0)
        self.add_recipe_button.setText("add recipe")
        self.current_recipe_id = None

        self.recipe_view_name.setText('')
        self.recipe_view_servings.setText('')
        self.recipe_view_time.setText('')
        self.recipe_view_ingredients.setText('')
        self.recipe_view_instructions.setText('')

        self.recipe_error_message.setText('')
        self.stackedWidget.setCurrentIndex(0)

        self.recipes_list_view.clear()
        self.recipes_menu_combobox.clear()

        recipes = recipes_database_management.get_all_recipes()
        for index in range(len(recipes)):
            new_recipe = QListWidgetItem(recipes[index][1])
            new_recipe.setData(Qt.ItemDataRole.UserRole, recipes[index][0])

            self.recipes_list_view.addItem(new_recipe)

            self.recipes_menu_combobox.addItem(recipes[index][1], recipes[index][0])

    def add_new_recipe(self, recipe_id:int|None=None) -> None:
        """
        adds a new recipe to the recipes list
        :param recipe_id: the existing recipe id if the recipe already exists
        """
        try:
            recipe_name = self.recipe_name_input.text().strip()
            if recipe_name == "":
                raise ValueError("Please enter a  recipe name")

            servings = self.servings_input.value()

            time = (int(self.time_hr_input.text()) * 60) + int(self.time_min_input.text())
            time = str(time)
            source = self.source_input.text().strip()

            if source == "":
                source = "None"

            ingredients = self.get_ingredients_from_table()
            if not ingredients:
                raise ValueError("Please enter at least one ingredient")

            instructions = self.get_instructions_from_table()
            if not instructions:
                raise ValueError("Please enter at least one instruction")

            if recipe_id is None:
                recipes_database_management.add_recipe(recipe_name, servings, time, ingredients, instructions, source)
            else:
                recipes_database_management.update_recipe(recipe_id, recipe_name, servings, time, ingredients, instructions, source)

            self.reset_recipes_pages()
        except ValueError as e:
            self.recipe_error_message.setText(str(e))

    def show_recipe_stats(self,item:QListWidgetItem) -> None:
        """
        shows the information of a recipe including name, time, servings, ingredients, and instructions
        :param item: the item in the recipes list that has been selected
        """
        recipe_id = item.data(Qt.ItemDataRole.UserRole)
        name, servings, time = recipes_database_management.get_recipe_info(recipe_id)
        ingredients = [f'{row[1]} {row[2]} {row[0]}' for row in recipes_database_management.get_recipe_ingredients(recipe_id)]
        instructions = [f'{row[0]}. {row[1]}' for row in recipes_database_management.get_recipe_instructions(recipe_id)]
        self.recipe_view_name.setText(item.text())
        self.recipe_view_servings.setText(f'Time: {time}')
        self.recipe_view_time.setText(f'Servings: {servings}')
        self.recipe_view_ingredients.setText(f'Ingredients:\n{"\n".join(ingredients)}')
        self.recipe_view_instructions.setText(f'Instructions:\n{"\n".join(instructions)}')

    def edit_recipe_setup(self, item:QListWidgetItem) -> None:
        """
        sets up the add recipe page to be able to edit the recipe
        :param item: the item in the list that has been selected
        """
        self.stackedWidget.setCurrentIndex(1)
        self.add_recipe_button.setText("update recipe")
        recipe_id = item.data(Qt.ItemDataRole.UserRole)
        self.current_recipe_id = recipe_id

        name, servings, time = recipes_database_management.get_recipe_info(recipe_id)

        time = int(time)


        ingredients = recipes_database_management.get_recipe_ingredients(recipe_id)
        instructions = recipes_database_management.get_recipe_instructions(recipe_id)

        self.recipe_name_input.setText(str(name))

        self.servings_input.setValue(servings)

        self.time_hr_input.setValue((time//60))
        self.time_min_input.setValue((time%60))

        for ingredient, quantity, measurement in ingredients:
            row = self.ingredients_table.rowCount()
            self.ingredients_table.insertRow(row)
            self.ingredients_table.setItem(row, 0, QTableWidgetItem(str(quantity)))
            self.ingredients_table.setItem(row, 1, QTableWidgetItem(measurement))
            self.ingredients_table.setItem(row, 2, QTableWidgetItem(ingredient))

        for step_number, instruction in instructions:
            row = self.instructions_table.rowCount()
            self.instructions_table.insertRow(row)
            self.instructions_table.setItem(row, 0, QTableWidgetItem(str(step_number)))
            self.instructions_table.setItem(row, 1, QTableWidgetItem(instruction))

    def ingredient_options_init(self) -> None:
        """
        creates the comboBox of the ingredients for the add recipe page
        """
        ingredients = reference_database_management.get_all_ingredients()
        for ingredient in ingredients:
            self.ingredient_name_input.addItem(ingredient)

    def update_ingredient(self, row:int) -> None:
        """
        a function to set up the ingredients inputs for editing an ingredient
        :param row: the row number of the ingredient selected for editing
        """
        quantity = self.ingredients_table.item(row, 0).text()
        measurement = self.ingredients_table.item(row, 1).text()
        ingredient = self.ingredients_table.item(row, 2).text()

        self.enter_quantity_input.setValue(float(quantity))
        self.measurement_drop_down.setCurrentText(measurement)
        self.ingredient_name_input.setCurrentText(ingredient)

        self.current_ingredient_row = row

    def update_instruction(self, row:int) -> None:
        """
        a function to set up the ingredients inputs for editing an ingredient
        :param row: the row number of the instruction selected for editing
        """
        instruction = self.instructions_table.item(row, 1).text()
        self.instructions_input.setText(instruction)
        self.current_instruction_row = row

    def load_menu(self) -> None:
        """
        loads the name of all recipes that are currently in the self.menu
        """
        self.menu_list.clear()

        for recipe in self.menu:
            recipe_name, recipe_servings, recipe_time = recipes_database_management.get_recipe_info(recipe)
            recipe_item = QListWidgetItem(recipe_name)
            recipe_item.setData(Qt.ItemDataRole.UserRole, recipe)

            self.menu_list.addItem(recipe_item)

        self.create_grocery_list()

    def create_grocery_list(self) -> None:
        """
        creates a dictionary of all ingredients and their measurements per serving for recipes in the menu
        """
        self.menu_ingredients.clear()
        for recipe in self.menu:
            ingredients_db = recipes_database_management.get_recipe_ingredients(recipe)
            name, servings, time = recipes_database_management.get_recipe_info(recipe)
            for ingredient in ingredients_db:
                if ingredient[0] not in self.menu_ingredients:
                    self.menu_ingredients[ingredient[0]] = {}
                if ingredient[2] not in self.menu_ingredients[ingredient[0]]:
                    self.menu_ingredients[ingredient[0]][ingredient[2]] = 0
                self.menu_ingredients[ingredient[0]][ingredient[2]] += (float(ingredient[1]) / servings)
        self.create_groceries_table()

    def create_groceries_table(self) -> None:
        """
        populates the groceries table with the total amount of each ingredient
        edits every time the servings are changed as well as when the menu is changed
        """
        self.grocery_list_table.clear()
        self.grocery_list_table.setRowCount(0)
        for ingredient in self.menu_ingredients:
            total_g = 0
            weights = reference_database_management.get_ingredient_weights(ingredient)
            measurement_type = "grams"
            for measure in self.menu_ingredients[ingredient]:
                mult = 1
                servings = self.servings_spinbox.value()
                match measure:
                    case "cup(s)":
                        mult = weights[0]
                    case "tablespoon(s)":
                        mult = weights[1]
                    case "teaspoon(s)":
                        mult = weights[2]
                    case "ea (each)":
                        measurement_type = "each"
                    case "oz":
                        mult = 28.35


                total_g += (mult * self.menu_ingredients[ingredient][measure]*servings)
                total_g = (total_g//1) + 1

            row = self.grocery_list_table.rowCount()
            self.grocery_list_table.insertRow(row)
            self.grocery_list_table.setItem(row, 2, QTableWidgetItem(ingredient))
            self.grocery_list_table.setItem(row, 0, QTableWidgetItem(str(total_g)))
            self.grocery_list_table.setItem(row, 1, QTableWidgetItem(measurement_type))

    def delete_recipe(self, item:QListWidgetItem) -> None:
        """
        removes a recipe from the database
        :param item: the item in the table that should be deleted
        """
        recipe_id = item.data(Qt.ItemDataRole.UserRole)
        recipes_database_management.delete_recipe(recipe_id)

        if recipe_id in self.menu:
            self.menu.remove(recipe_id)
            self.load_menu()

        self.reset_recipes_pages()

    def delete_instruction(self, row:int) -> None:
        """
        deletes an instruction from the instructions table
        :param row: the row number of the instruction that is being deleted
        """
        self.instructions_table.removeRow(row)
        for row in range(self.instructions_table.rowCount()):
            self.instructions_table.setItem(row, 0, QTableWidgetItem(f'{row +1}'))

    def remove_recipe_from_menu(self, item:QListWidgetItem) -> None:
        """
        removes a recipe form the menu
        :param item: the item of the recipe that is being removed
        """
        recipe_id = item.data(Qt.ItemDataRole.UserRole)
        self.menu.remove(recipe_id)

        self.load_menu()

