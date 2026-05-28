AVAILABLE_INGREDIENTS = {
    "milk": 1.5,
    "eggs": 0.2,
    "rice": 0.3,
}


def get_ingredient_price(name: str) -> float:
    """
    Get the price of an ingredient from the AVAILABLE_INGREDIENTS dictionary.

    :param name: Name of the ingredient.
    :return: The price of the ingredient.
    :raises KeyError: If the ingredient is not available.
    """
    try:
        return AVAILABLE_INGREDIENTS[name]
    except KeyError as exc:
        raise KeyError(f"Ingredient '{name}' is not available.") from exc


def add_available_ingredient(name: str, price: float) -> None:
    """
    Add a new ingredient and its price to the AVAILABLE_INGREDIENTS dictionary.

    :param name: Name of the ingredient.
    :param price: Price of the ingredient per unit, must be non-negative.
    :raises ValueError: If price is negative or ingredient already exists.
    """
    normalized_name = _normalize_ingredient_name(name)
    if normalized_name in AVAILABLE_INGREDIENTS:
        raise ValueError(f"Ingredient '{normalized_name}' already exists in available ingredients.")
    if price < 0:
        raise ValueError("Ingredient price must be non-negative.")
    AVAILABLE_INGREDIENTS[normalized_name] = float(price)


def get_all_available_ingredients() -> dict:
    """
    Get a copy of the AVAILABLE_INGREDIENTS dictionary.

    :return: A dictionary of ingredient names to prices.
    """
    return dict(AVAILABLE_INGREDIENTS)


def _normalize_ingredient_name(name: str) -> str:
    """Internal helper to normalize ingredient names."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Ingredient name must be a non-empty string.")
    return name.strip().lower()


class GroceryBudgeting:
    """
    A class to manage a grocery budget, pantry stock, and transactions.

    Attributes:
        initial_budget (float): The initial budget set by the user.
        remaining_budget (float): The remaining budget after purchases.
        pantry (dict[str, int]): Mapping of ingredient names to quantities held.
        transactions (list[dict]): List of purchase transaction records.
        ingredients (dict[str, float]): Mapping of ingredient names to their prices.
    """

    def __init__(self, initial_budget: float = 0.0):
        """
        Initialize the GroceryBudgeting system with a budget and default ingredients.

        The pantry is initialized to track all ingredients currently present in
        AVAILABLE_INGREDIENTS, each with quantity 0.

        :param initial_budget: Initial grocery budget, must be non-negative.
        :raises ValueError: If initial_budget is negative.
        """
        if initial_budget < 0:
            raise ValueError("Initial budget must be non-negative.")

        self.initial_budget: float = float(initial_budget)
        self.remaining_budget: float = float(initial_budget)

        # Snapshot of available ingredients at initialization
        self.ingredients: dict[str, float] = get_all_available_ingredients()

        # Pantry tracks all known ingredients with zero initial quantity
        self.pantry: dict[str, int] = {name: 0 for name in self.ingredients}

        # List of purchase records
        self.transactions: list[dict] = []

    # ------------------------------------------------------------------ #
    # Budget management
    # ------------------------------------------------------------------ #
    def set_budget(self, budget: float) -> None:
        """
        Set the initial grocery budget or update it.

        This method resets both the initial and remaining budget to the
        specified value.

        :param budget: The budget amount to set, must be non-negative.
        :raises ValueError: If budget is negative.
        """
        if budget < 0:
            raise ValueError("Budget must be non-negative.")
        self.initial_budget = float(budget)
        self.remaining_budget = float(budget)

    def view_remaining_budget(self) -> float:
        """
        Return the current remaining budget.

        :return: The remaining budget.
        """
        return self.remaining_budget

    def total_spent(self) -> float:
        """
        Calculate the total amount spent compared to the initial budget.

        :return: The total amount spent so far.
        """
        return float(self.initial_budget - self.remaining_budget)

    # ------------------------------------------------------------------ #
    # Ingredient and pantry management
    # ------------------------------------------------------------------ #
    def add_ingredient(self, name: str, price: float) -> None:
        """
        Add a new ingredient to the available ingredients list for this manager.

        This does not modify the global AVAILABLE_INGREDIENTS; callers should
        use add_available_ingredient() for that, and then update any existing
        GroceryBudgeting instances if desired.

        :param name: Name of the ingredient.
        :param price: Price of the ingredient per unit, must be non-negative.
        :raises ValueError: If price is negative or ingredient already exists.
        """
        normalized_name = _normalize_ingredient_name(name)
        if normalized_name in self.ingredients:
            raise ValueError(f"Ingredient '{normalized_name}' already exists in this manager.")
        if price < 0:
            raise ValueError("Ingredient price must be non-negative.")

        self.ingredients[normalized_name] = float(price)
        # Ensure pantry tracks it with initial zero quantity
        if normalized_name not in self.pantry:
            self.pantry[normalized_name] = 0

    def view_available_ingredients(self) -> dict:
        """
        Return the list of available ingredients and their prices known
        to this GroceryBudgeting instance.

        :return: A dictionary of available ingredients and their prices.
        """
        return dict(self.ingredients)

    def view_pantry_inventory(self) -> dict:
        """
        Return the current pantry inventory.

        :return: A dictionary of pantry items and their quantities.
        """
        return dict(self.pantry)

    def consume_ingredient(self, name: str, quantity: int) -> None:
        """
        Consume an ingredient from the pantry.

        :param name: Name of the ingredient.
        :param quantity: Quantity to consume, must be positive.
        :raises ValueError: If quantity is not positive, ingredient is unknown,
                            or quantity exceeds current stock.
        """
        if quantity <= 0:
            raise ValueError("Quantity to consume must be positive.")

        normalized_name = _normalize_ingredient_name(name)

        if normalized_name not in self.pantry:
            raise ValueError(f"Ingredient '{normalized_name}' is not tracked in the pantry.")

        current_qty = self.pantry[normalized_name]
        if quantity > current_qty:
            raise ValueError(
                f"Insufficient quantity of '{normalized_name}' in pantry. "
                f"Requested {quantity}, available {current_qty}."
            )

        self.pantry[normalized_name] = current_qty - quantity

    # ------------------------------------------------------------------ #
    # Purchasing and transactions
    # ------------------------------------------------------------------ #
    def purchase_ingredient(self, name: str, quantity: int) -> None:
        """
        Record the purchase of an ingredient and update pantry and budget.

        :param name: Name of the ingredient.
        :param quantity: Quantity to purchase, must be positive.
        :raises ValueError: If quantity is not positive, budget is zero or
                            insufficient, or ingredient is unavailable.
        """
        if quantity <= 0:
            raise ValueError("Purchase quantity must be a positive integer.")

        if self.initial_budget == 0:
            raise ValueError(
                "No budget set (initial budget is 0). Set a positive budget before making purchases."
            )

        if self.remaining_budget <= 0:
            raise ValueError("No remaining budget available for purchases.")

        normalized_name = _normalize_ingredient_name(name)

        if normalized_name not in self.ingredients:
            raise ValueError(
                f"Ingredient '{normalized_name}' is not available in this manager's ingredient list."
            )

        price = self.ingredients[normalized_name]
        total_cost = price * quantity

        if total_cost > self.remaining_budget + 1e-9:
            raise ValueError(
                f"Insufficient budget to purchase {quantity} of '{normalized_name}'. "
                f"Required {total_cost:.2f}, available {self.remaining_budget:.2f}."
            )

        # Deduct from budget
        self.remaining_budget -= total_cost

        # Update pantry
        current_qty = self.pantry.get(normalized_name, 0)
        self.pantry[normalized_name] = current_qty + quantity

        # Record transaction
        transaction_record = {
            "ingredient": normalized_name,
            "quantity": int(quantity),
            "unit_price": float(price),
            "total_cost": float(total_cost),
        }
        self.transactions.append(transaction_record)

    def list_grocery_transactions(self) -> list:
        """
        List all grocery purchase transactions made over time.

        Each transaction is represented as a dictionary with keys:
        'ingredient', 'quantity', 'unit_price', and 'total_cost'.

        :return: A list of transaction records detailing purchases.
        """
        # Return a shallow copy to prevent external mutation
        return list(self.transactions)
