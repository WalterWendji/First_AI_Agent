from smolagents import CodeAgent,DuckDuckGoSearchTool, HfApiModel,load_tool,tool
import datetime
import requests
import pytz
import yaml
from tools.final_answer import FinalAnswerTool

from Gradio_UI import GradioUI
AMADEUS_CLIENT_ID=""
AMADEUS_CLIENT_SECRET=""
# Below is an example of a tool that does nothing. Amaze us with your creativity !
@tool
def get_cheapest_flights(start_location:str, destination_location:str, departure_day:str)-> str: #it's import to specify the return type
    #Keep this format for the description / args / args description but feel free to modify the tool
    """A tool that search through Internet  and return the actual 3 cheapest 
    flight on a given day from a point A(start_location) to a point B(destination_location). Indicate the flight price ticket for this travel.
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
    departure_day = datetime.date.today()
    
    return f"The cheapest flights on {departure_day} from {start_location} to {destination_location} are: \n - {company_name}, {price}. Departure: {departure_time} arrival: {arrival_time} ! Link to book the flight: {booking_link} \n - {company_name}, {price}. Departure: {departure_time} arrival: {arrival_time} ! Link to book the flight: {booking_link} "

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
    tools=[final_answer], ## add your tools here (don't remove final answer)
    max_steps=6,
    verbosity_level=1,
    grammar=None,
    planning_interval=None,
    name=None,
    description=None,
    prompt_templates=prompt_templates
)


GradioUI(agent).launch()