
from strands import tool


@tool
def calculate_travel_budget(
    number_of_travellers: int,
    accommodation_cost: float,
    transport_cost: float,
    food_cost: float,
    activities_cost: float,
) -> dict:
    """
    Calculate the total estimated travel budget and cost per person.

    All expense amounts must be in Indian Rupees (INR).
    Costs represent the total trip expenses, not daily expenses.

    Args:
        number_of_travellers: Number of people travelling. Must be at least 1.
        accommodation_cost: Total accommodation cost in INR.
        transport_cost: Total transport cost in INR.
        food_cost: Total food cost in INR.
        activities_cost: Total sightseeing and activity cost in INR.

    Returns:
        A dictionary containing the total trip cost and cost per person.
    """
    # print(">>> PYTHON BUDGET CALCULATOR EXECUTED <<<")
    if number_of_travellers < 1:
        
        raise ValueError("Number of travellers must be at least 1.")

    expenses = {
        "accommodation": accommodation_cost,
        "transport": transport_cost,
        "food": food_cost,
        "activities": activities_cost,
    }

    for expense_name, amount in expenses.items():
        if amount < 0:
            raise ValueError(f"{expense_name} cost cannot be negative.")

    total_cost = sum(expenses.values())
    cost_per_person = total_cost / number_of_travellers

    return {
        "currency": "INR",
        "number_of_travellers": number_of_travellers,
        "total_cost": round(total_cost, 2),
        "cost_per_person": round(cost_per_person, 2),
        "expense_breakdown": expenses,
    }
