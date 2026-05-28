#!/usr/bin/env python
import warnings
import os
from crew import EngineeringTeam

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# Create output directory if it doesn't exist
os.makedirs('output', exist_ok=True)

requirements = """
A simple grocery budgeting and pantry-stock management system.
The system should allow users set an initial grocery budget. If it is 0, which is default, the system should not allow any further actions.
The system should allow users to buy ingredient from the available ingredients list, they then will be listed in their pantry with quantity specified.
The system should allow users to record purchases of ingredients, specifying quantity and automatically calculating the total cost.
The system should deduct the purchase cost from the user's remaining grocery budget.
The system should increase pantry quantities when a purchase is made.
The system should prevent users from making purchases if they have no budget left.
The system should allow users to manually remove or consume ingredients from the pantry (e.g., "use 2 eggs").
The system should prevent users from removing more of an ingredient than they currently have.
The system should allow users to view their remaining budget at any point in time.
The system should allow users to view their pantry inventory at any point in time.
The system should allow users to list all grocery transactions the user has made over time.
The system should calculate the total amount spent compared to the initial budget.
The system starts with 3 default ingredients: "milk" ($1.50), "eggs" ($0.20), and "rice" ($0.30).
The system should allow users to add new ingredients to the available ingredients list by specifying the ingredient name and its price in dollars.
The system should allow users to view all available ingredients and their prices.
"""
module_name = "grocery_budget.py"
class_name = "GroceryBudgeting"


def run():
    """
    Run the engineering team crew.
    """
    inputs = {
        'requirements': requirements,
        'module_name': module_name,
        'class_name': class_name
    }

    # Create and run the crew
    EngineeringTeam().crew().kickoff(inputs=inputs)


if __name__ == "__main__":
    run()