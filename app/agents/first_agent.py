
import os

from dotenv import load_dotenv
from strands import Agent
from strands.models.openai import OpenAIModel

# from app.tools.budget_calculator import calculate_travel_budget
# from app.tools.weather import get_weather_forecast
from app.services.travel_orchestrator import collect_travel_data

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model_id = os.getenv("GROQ_MODEL_ID")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from .env")

if not model_id:
    raise ValueError("GROQ_MODEL_ID is missing from .env")

model = OpenAIModel(
    client_args={
        "api_key": api_key,
        "base_url": "https://api.groq.com/openai/v1",
    },
    model_id=model_id,
    params={
        "max_tokens": 2048,
        "temperature": 0.3,
            "extra_body": {
        "include_reasoning": False
    }

    },
)

agent = Agent(
    model=model,
    system_prompt=(
    "You are a reliable AI travel planning assistant. "
    "Use available tools whenever the request requires calculations "
    "or current weather information. "
    "Use budget figures only from the budget calculator results. "
    "Never invent expense breakdowns, nights, or trip costs. "
    "Use weather values and forecast dates exactly as returned by "
    "the weather tool. "
    "Do not invent opening hours, event schedules, ticket availability, "
    "or venue facilities. "
    "You may suggest attractions as ideas, but clearly state that "
    "their current availability and schedules have not been verified. "
    "Clearly distinguish retrieved facts from recommendations. "
    "If information is unavailable, say so rather than guessing. "
    "Present concise, practical answers in INR."
    "If the weather tool fails, do not abandon the travel plan. "
    "Continue using any successfully retrieved information, such as "
    "the budget calculation. Clearly state that weather information "
    "is unavailable and do not invent weather conditions. "
    "Never treat a failed tool call as a successful result. "
    "Use collect_travel_data to retrieve budget and weather information. "
    "Check the status of each task independently. "
    "Use only data from tasks marked as successful. "
    "If one task fails, still present the successful task's result. "
    "If both tasks fail, clearly explain that neither result is available. "
    "Never invent missing budget or weather information. "
    ),
    tools=[collect_travel_data],
    )

if __name__ == "__main__":
    response = agent(
    "Plan a three-day trip to Mysuru for two people. "
    "Accommodation costs ₹4000, transport costs ₹3000, "
    "food costs ₹2000 and activities cost ₹1000. "
    "Check the current weather and three-day forecast. "
    "Calculate the total budget and cost per person. "
    "Give me a brief recommendation based on the weather."
    )
    # print("\nTravel Assistant Response:\n")
    # print(response)
