
from app.tools.budget_calculator import calculate_travel_budget

result = calculate_travel_budget(
    number_of_travellers=2,
    accommodation_cost=4000,
    transport_cost=3000,
    food_cost=2000,
    activities_cost=1000,
)
print(result)
