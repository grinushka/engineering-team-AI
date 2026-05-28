import gradio as gr

from grocery_budget import (
    GroceryBudgeting,
    AVAILABLE_INGREDIENTS,
    add_available_ingredient,
    get_all_available_ingredients,
)


# Global single-user manager instance
manager = GroceryBudgeting(initial_budget=0.0)


def _ingredient_display_name(name: str, price: float) -> str:
    return f"{name} - ${price:.2f}"


def _build_dropdown_choices() -> list[str]:
    ingredients = get_all_available_ingredients()
    # Sort by ingredient name for consistency
    return [
        _ingredient_display_name(name, price)
        for name, price in sorted(ingredients.items(), key=lambda x: x[0])
    ]


def _extract_ingredient_name(display_value: str) -> str:
    # Expected pattern: "name - $price"
    if not display_value:
        return ""
    return display_value.split(" - ", 1)[0].strip().lower()


def refresh_state():
    """Return current remaining budget, pantry, and transactions."""
    return (
        f"{manager.view_remaining_budget():.2f}",
        manager.view_pantry_inventory(),
        manager.list_grocery_transactions(),
        f"{manager.total_spent():.2f}",
    )


def set_budget(budget: float):
    try:
        manager.set_budget(budget)
        remaining, pantry, txs, spent = refresh_state()
        status = f"Budget set to ${budget:.2f}"
    except ValueError as e:
        remaining, pantry, txs, spent = refresh_state()
        status = f"Error: {e}"
    return status, remaining, spent


def make_purchase(ingredient_display: str, quantity: int):
    name = _extract_ingredient_name(ingredient_display)
    if not name:
        status = "Error: Please select an ingredient."
        remaining, pantry, txs, spent = refresh_state()
        return status, remaining, pantry, txs, spent

    try:
        manager.purchase_ingredient(name, quantity)
        status = f"Purchased {quantity} of '{name}'."
    except Exception as e:
        status = f"Error: {e}"

    remaining, pantry, txs, spent = refresh_state()
    return status, remaining, pantry, txs, spent


def consume_ingredient(ingredient_display: str, quantity: int):
    name = _extract_ingredient_name(ingredient_display)
    if not name:
        status = "Error: Please select an ingredient."
        _, pantry, txs, _ = refresh_state()
        return status, pantry

    try:
        manager.consume_ingredient(name, quantity)
        status = f"Consumed {quantity} of '{name}'."
    except Exception as e:
        status = f"Error: {e}"

    _, pantry, _, _ = refresh_state()
    return status, pantry


def view_transactions_inventory():
    remaining, pantry, txs, spent = refresh_state()
    return remaining, spent, pantry, txs


def manage_add_ingredient(name: str, price: float):
    # Normalize empty name handling
    name = (name or "").strip()
    if not name:
        status = "Error: Ingredient name cannot be empty."
        ingredients_view = get_all_available_ingredients()
        choices = _build_dropdown_choices()
        return status, ingredients_view, gr.Dropdown(choices=choices), gr.Dropdown(choices=choices)

    try:
        # Update global AVAILABLE_INGREDIENTS
        add_available_ingredient(name, price)

        # Ensure manager knows about new ingredient and tracks it in pantry with quantity 0
        normalized_name = name.strip().lower()
        if normalized_name not in manager.ingredients:
            manager.ingredients[normalized_name] = float(price)
        if normalized_name not in manager.pantry:
            manager.pantry[normalized_name] = 0

        status = f"Added ingredient '{normalized_name}' at ${price:.2f}."
    except Exception as e:
        status = f"Error: {e}"

    ingredients_view = get_all_available_ingredients()
    choices = _build_dropdown_choices()

    # Return updated dropdown components so Gradio applies new choices
    updated_purchase_dd = gr.Dropdown(choices=choices)
    updated_consume_dd = gr.Dropdown(choices=choices)

    return status, ingredients_view, updated_purchase_dd, updated_consume_dd


def build_app():
    ingredient_choices = _build_dropdown_choices()

    with gr.Blocks(title="Grocery Budgeting Demo") as demo:
        gr.Markdown("# Grocery Budgeting & Pantry Demo")

        with gr.Tabs():
            # ---------------- Set Budget Tab ----------------
            with gr.Tab("Set Budget"):
                gr.Markdown("Set or update your initial grocery budget. If it is 0, purchases are disabled.")
                budget_input = gr.Number(
                    label="Initial Budget ($)",
                    value=0.0,
                    minimum=0,
                    precision=2,
                )
                set_budget_btn = gr.Button("Set Budget")
                set_budget_status = gr.Textbox(
                    label="Status",
                    interactive=False,
                )
                remaining_budget_sb = gr.Textbox(
                    label="Remaining Budget ($)",
                    value="0.00",
                    interactive=False,
                )
                total_spent_sb = gr.Textbox(
                    label="Total Spent ($)",
                    value="0.00",
                    interactive=False,
                )

                set_budget_btn.click(
                    fn=set_budget,
                    inputs=[budget_input],
                    outputs=[set_budget_status, remaining_budget_sb, total_spent_sb],
                )

            # ---------------- Make Purchase Tab ----------------
            with gr.Tab("Make Purchase"):
                gr.Markdown("Buy ingredients; cost is deducted from your budget and added to pantry.")
                purchase_ingredient_dd = gr.Dropdown(
                    label="Select Ingredient",
                    choices=ingredient_choices,
                    value=ingredient_choices[0] if ingredient_choices else None,
                )
                purchase_quantity = gr.Number(
                    label="Quantity to Purchase",
                    value=1,
                    precision=0,
                    minimum=1,
                )
                purchase_btn = gr.Button("Make Purchase")
                purchase_status = gr.Textbox(
                    label="Status",
                    interactive=False,
                )
                remaining_budget_mp = gr.Textbox(
                    label="Remaining Budget ($)",
                    value="0.00",
                    interactive=False,
                )
                pantry_view_mp = gr.JSON(
                    label="Pantry Inventory",
                )
                transactions_view_mp = gr.JSON(
                    label="Transactions",
                )

                purchase_btn.click(
                    fn=make_purchase,
                    inputs=[purchase_ingredient_dd, purchase_quantity],
                    outputs=[purchase_status, remaining_budget_mp, pantry_view_mp, transactions_view_mp],
                )

            # ---------------- Consume/Remove Ingredient Tab ----------------
            with gr.Tab("Consume/Remove Ingredient"):
                gr.Markdown("Use or remove ingredients from your pantry.")
                consume_ingredient_dd = gr.Dropdown(
                    label="Select Ingredient",
                    choices=ingredient_choices,
                    value=ingredient_choices[0] if ingredient_choices else None,
                )
                consume_quantity = gr.Number(
                    label="Quantity to Consume",
                    value=1,
                    precision=0,
                    minimum=1,
                )
                consume_btn = gr.Button("Consume / Remove")
                consume_status = gr.Textbox(
                    label="Status",
                    interactive=False,
                )
                pantry_view_consume = gr.JSON(
                    label="Pantry Inventory",
                )

                consume_btn.click(
                    fn=consume_ingredient,
                    inputs=[consume_ingredient_dd, consume_quantity],
                    outputs=[consume_status, pantry_view_consume],
                )

            # ---------------- View Transactions & Inventory Tab ----------------
            with gr.Tab("View Transactions & Inventory"):
                gr.Markdown("View your remaining budget, total spent, pantry inventory, and all purchase transactions.")
                remaining_budget_vi = gr.Textbox(
                    label="Remaining Budget ($)",
                    value="0.00",
                    interactive=False,
                )
                total_spent_vi = gr.Textbox(
                    label="Total Spent ($)",
                    value="0.00",
                    interactive=False,
                )
                pantry_view_vi = gr.JSON(
                    label="Pantry Inventory",
                )
                transactions_view_vi = gr.JSON(
                    label="All Transactions",
                )
                refresh_btn = gr.Button("Refresh")

                refresh_btn.click(
                    fn=view_transactions_inventory,
                    inputs=[],
                    outputs=[remaining_budget_vi, total_spent_vi, pantry_view_vi, transactions_view_vi],
                )

            # ---------------- Manage Ingredients Tab ----------------
            with gr.Tab("Manage Ingredients"):
                gr.Markdown(
                    "Add new ingredients and see the list of all available ingredients. "
                    "New ingredients will appear in the purchase and consume dropdowns."
                )
                new_ing_name = gr.Textbox(
                    label="New Ingredient Name",
                    placeholder="e.g., apples",
                )
                new_ing_price = gr.Number(
                    label="Price per Unit ($)",
                    value=0.0,
                    minimum=0,
                    precision=2,
                )
                add_ing_btn = gr.Button("Add Ingredient")
                manage_status = gr.Textbox(
                    label="Status",
                    interactive=False,
                )
                available_ingredients_view = gr.JSON(
                    label="Available Ingredients (Name -> Price)",
                    value=get_all_available_ingredients(),
                )

                # When adding a new ingredient, also update purchase and consume dropdowns
                add_ing_btn.click(
                    fn=manage_add_ingredient,
                    inputs=[new_ing_name, new_ing_price],
                    outputs=[
                        manage_status,
                        available_ingredients_view,
                        purchase_ingredient_dd,
                        consume_ingredient_dd,
                    ],
                )

        # Initial refresh for View tab widgets (optional but consistent)
        init_remaining, init_pantry, init_txs, init_spent = refresh_state()
        remaining_budget_sb.value = init_remaining
        total_spent_sb.value = init_spent
        remaining_budget_mp.value = init_remaining
        pantry_view_mp.value = init_pantry
        transactions_view_mp.value = init_txs
        remaining_budget_vi.value = init_remaining
        total_spent_vi.value = init_spent
        pantry_view_vi.value = init_pantry
        transactions_view_vi.value = init_txs
        pantry_view_consume.value = init_pantry

    return demo


app = build_app()

if __name__ == "__main__":
    app.launch()