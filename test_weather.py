
from app.tools.weather import get_weather_forecast

result = get_weather_forecast("Mysuru")

print("Location:")
print(result["location"])

print("\nCurrent Weather:")
print(result["current_weather"])

print("\nThree-Day Forecast:")
print(result["daily_forecast"])
