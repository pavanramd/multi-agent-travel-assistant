
from strands import tool

from app.tools.budget_calculator import calculate_travel_budget
from app.tools.weather import get_weather_forecast


@tool
def collect_travel_data(
    number_of_travellers: int,
    accommodation_cost: float,
    transport_cost: float,
    food_cost: float,
    activities_cost: float,
    location: str,
) -> dict:
    """
    Collect budget and weather information independently.

    Args:
        number_of_travellers: Number of people travelling.
        accommodation_cost: Total accommodation cost in INR.
        transport_cost: Total transport cost in INR.
        food_cost: Total food cost in INR.
        activities_cost: Total activity cost in INR.
        location: Destination city for the weather forecast.

    Returns:
        A dictionary containing separate budget and weather statuses,
        their successful data, and any error messages.
    """

    results = {
        "budget": {
            "status": "not_started",
            "data": None,
            "error": None,
        },
        "weather": {
            "status": "not_started",
            "data": None,
            "error": None,
        },
    }

    # Task 1: Calculate budget independently.
    try:
        budget = calculate_travel_budget(
            number_of_travellers=number_of_travellers,
            accommodation_cost=accommodation_cost,
            transport_cost=transport_cost,
            food_cost=food_cost,
            activities_cost=activities_cost,
        )

        results["budget"]["status"] = "success"
        results["budget"]["data"] = budget

    except Exception as error:
        results["budget"]["status"] = "failed"
        results["budget"]["error"] = str(error)

    # Task 2: Retrieve weather independently.
    try:
        weather = get_weather_forecast(location)

        results["weather"]["status"] = "success"
        results["weather"]["data"] = weather

    except Exception as error:
        results["weather"]["status"] = "failed"
        results["weather"]["error"] = str(error)
    successful_tasks = sum(
        1
        for task in results.values()
        if task["status"] == "success"
    )

    if successful_tasks == 2:
        results["overall_status"] = "complete"
    elif successful_tasks == 1:
        results["overall_status"] = "partial"
    else:
        results["overall_status"] = "failed"

    return results
