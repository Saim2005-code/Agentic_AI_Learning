import os
import certifi
import requests
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_classic import hub
from langsmith import Client
from langchain.tools import tool

from langchain_classic.agents import create_react_agent
from langchain_classic.agents import AgentExecutor

os.environ["SSL_CERT_FILE"] = certifi.where()
load_dotenv()
groq_api_key = os.getenv("api_key")
tavily_api_key = os.getenv("tavily_api_key")
weather_source = os.getenv("weather_api")

search_tool = TavilySearchResults(max_results=2)

@tool
def fetch_weather_data(city:str) -> str:
    """Fetch the current weather information for a given city."""

    url = (f"https://api.weatherstack.com/current"
           f"access_key={weather_source}&query={city}"
           )
    response =  requests.get(url)

    data = response.json()

    if "current" not in data:
        return f"Couldn't fetch the current weather data for {city}"

    return (
        f"City: {city}\n"
        f"Temperature: {data['current']['temperature']}°\n"
        f"Weather: {data['current']['weather_description'][0]}\n"
        f"Humidity: {data['current']['humidity']}%\n"
    )


llm = ChatGroq(
    model = "qwen/qwen3.8-27b",
    temperature=0,
    api_key=groq_api_key
)

client = Client()
prompt = client.pull_prompt("react-agent/csa-react-prompt",
    dangerously_pull_public_prompt=True
)

tools = [search_tool, fetch_weather_data]

agent = create_react_agent(
    llm=llm,
    tools=tools,
    prompt=prompt
)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_error=True
)

response = agent_executor.invoke({
    "input": ("what is the current weather details of the current capital of Australia"),
    "chat_history":"",
    "session_id":"session_001",
    "system_prompt":"You are a helpful research assistant"
})

#print(response["output"])