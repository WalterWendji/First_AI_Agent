from smolagents import CodeAgent,DuckDuckGoSearchTool, HfApiModel,load_tool,tool
import datetime
import requests
import pytz
import yaml
import os
from tools.final_answer import FinalAnswerTool
from tools.web_search import DuckDuckGoSearchTool

from Gradio_UI import GradioUI
amadeus_client_id = os.getenv("AMADEUS_CLIENT_ID")
amadeus_client_secret = os.getenv("AMADEUS_CLIENT_SECRET")

def get_access_token():
    """
        Authenticate with Amadeus API and return an access token.
    """
    url="https://test.api.amadeus.com/v1/security/oauth2/token"
    payload = {
        "grant_type": "client_credentials",
        "client_id": amadeus_client_id,
        "client_secret": amadeus_client_secret
    }
    response = requests.post(url, data=payload)
    response.raise_for_status()
    return response.json()["access_token"]

    
# Below is an example of a tool that does nothing. Amaze us with your creativity !
@tool
def get_cheapest_flights(start_location:str, destination_location:str, departure_day:str)-> dict: #it's import to specify the return type
    #Keep this format for the description / args / args description but feel free to modify the tool
    """A tool that search for the 3 cheapest flights using Amadeus API.
    Args:
        start_location: The place from which the flight will be taken
        destination_location: The place of arrival
        departure_day: The day when the flight will be taken. If no day is provided take the current day by default.
    Variables:
        company_name: The airport or company name that offers the flight. You will fetch this info from the website
        departure_time: The time when the plane will take off.
        arrival_time: The time when the plan will land
        price: The price of the flight ticket
        booking_link: Link of the website or the company that offers the flight.
        passenger: number of passengers. If no passenger has been mentioned take 1 as default.
    Returns:
        dict: JSON with the 3 cheapest flights
    """
    if not departure_day:
        departure_day = datetime.date.today().isoformat()
        
    token = get_access_token()
    url = "https://test.api.amadeus.com/v2/shopping/flight-offers"
    headers = {"Authorization": f"Bearer {token}"}

    params = {
        "originLocationCode": start_location,
        "destinationLocationCode": destination_location,
        "departureDate": departure_day,
        "adults": 1,
        "max": 3,
        "currencyCode": "USD"
    }

    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()
    data = response.json()

    flights =  []
    for offer in data.get("data", []):
        price = offer["price"]["total"]

        segments = offer["itineraries"][0]["segments"]
        first_segment = segments[0]
        last_segment = segments[-1]
        
        #itinerary = offer["itineraries"][0]["segments"]
        #airline = itinerary["carrierCode"]
        departure_time = itinerary["departure"]["at"]
        arrival_time = itinerary["arrival"]["at"]

        flights.append({
            "airline": airline,
            "price": float(price),
            "currency": "USD",
            "departure_time": first_segment["departure"]["at"],
            "arrival_time": last_segment["arrival"]["at"],
            "duration": offer["itineraries"][0]["duration"],
            "booking_link": None #Amadeus doesn't five direct booking links. So you can search in internet for the booking link
        })

        flights = sorted(flights, key=lambda f: f["price"])[:3]
    return {"flights": flights}

@tool
def get_current_time_in_timezone(timezone: str) -> str:
    """A tool that fetches the current local time in a specified timezone.
    Args:
        timezone: A string representing a valid timezone (e.g., 'America/New_York').
    """
    try:
        # Create timezone object
        tz = pytz.timezone(timezone)
        # Get current time in that timezone
        local_time = datetime.datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")
        return f"The current local time in {timezone} is: {local_time}"
    except Exception as e:
        return f"Error fetching time for timezone '{timezone}': {str(e)}"

final_answer = FinalAnswerTool()
web_search = DuckDuckGoSearchTool()
# If the agent does not answer, the model is overloaded, please use another model or the following Hugging Face Endpoint that also contains qwen2.5 coder:
# model_id='https://pflgm2locj2t89co.us-east-1.aws.endpoints.huggingface.cloud' 

model = HfApiModel(
max_tokens=2096,
temperature=0.5,
model_id='Qwen/Qwen2.5-Coder-32B-Instruct',# it is possible that this model may be overloaded
custom_role_conversions=None,
)


# Import tool from Hub
image_generation_tool = load_tool("agents-course/text-to-image", trust_remote_code=True)

with open("prompts.yaml", 'r') as stream:
    prompt_templates = yaml.safe_load(stream)
    
agent = CodeAgent(
    model=model,
    tools=[final_answer, get_cheapest_flights], ## add your tools here (don't remove final answer)
    max_steps=6,
    verbosity_level=1,
    grammar=None,
    planning_interval=None,
    name=None,
    description=None,
    prompt_templates=prompt_templates
)


GradioUI(agent).launch()