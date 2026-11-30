import os
import sys
import asyncio
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_groq import ChatGroq

load_dotenv(override=True)
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
AVIATION_STACK_API_KEY = os.getenv("AVIATIONSTACK_API_KEY")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

WEATHER_SERVER_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "custom_weather_mcp_server.py"
)

client = MultiServerMCPClient(
    {
        "tavily": {
            "transport": "streamable_http",
            "url": f"https://mcp.tavily.com/mcp/?tavilyApiKey={TAVILY_API_KEY}"
        },
        "aviationstack": {
            "transport": "stdio",
            "command": sys.executable,
            "args": [
                "-m",
                "aviationstack_mcp",
                "mcp",
                "run"
            ],
            "env": {
                "AVIATION_STACK_API_KEY": AVIATION_STACK_API_KEY or ""
            }
        },
        "weather": {
            "transport": "stdio",
            "command": sys.executable,
            "args": [
                WEATHER_SERVER_PATH
            ],
            "env": {
                "OPENWEATHER_API_KEY": OPENWEATHER_API_KEY or ""
            }
        }
    }
)

search_tool = None
aviation_tools = {}

async def initialize_mcp():

    global search_tool
    global aviation_tools

    if search_tool is not None and aviation_tools:
        return

    tools = await client.get_tools()

    print("\nAvailable MCP Tools:\n")

    for tool in tools:
        print(tool.name)

    search_tool = next(
        (tool for tool in tools if tool.name == "tavily_search"),
        None
    )

    aviation_tools = {
        tool.name: tool
        for tool in tools
        if tool.name != "tavily_search"
    }


async def tavily_mcp_search(query: str):
    await initialize_mcp()
    if search_tool is None:
        return "Tavily search tool unavailable"
    return await search_tool.ainvoke({"query": query})


async def aviation_mcp_call(
    tool_name: str,
    tool_args: dict = None
):
    tools = await client.get_tools()
    tool = next((t for t in tools if t.name == tool_name), None)
    if tool is None:
        return f"Aviation tool '{tool_name}' unavailable"
    return await tool.ainvoke(tool_args or {})



async def get_airports():

    await initialize_mcp()

    tool = aviation_tools.get("list_airports")

    if not tool:
        return "Airport tool unavailable"

    result = await tool.ainvoke({})

    return result


async def get_airlines():

    await initialize_mcp()

    tool = aviation_tools.get("list_airlines")

    if not tool:
        return "Airline tool unavailable"

    result = await tool.ainvoke({})

    return result





weather_tool = None
forecast_tool = None


async def initialize_weather_tools():
    global weather_tool, forecast_tool

    if weather_tool is not None and forecast_tool is not None:
        return

    tools = await client.get_tools()

    weather_tool = next(
        (t for t in tools if t.name == "get_current_weather"),
        None
    )

    forecast_tool = next(
        (t for t in tools if t.name == "get_forecast"),
        None
    )


async def weather_mcp_search(city: str):
    await initialize_weather_tools()
    if weather_tool is None:
        return {"city": city, "error": "Weather tool unavailable"}
    return await weather_tool.ainvoke({"city": city})


async def forecast_mcp_search(city: str):
    await initialize_weather_tools()
    if forecast_tool is None:
        return {"city": city, "error": "Forecast tool unavailable", "forecast": []}
    return await forecast_tool.ainvoke({"city": city})


# Destination extraction
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
llm = ChatGroq(model=GROQ_MODEL)

def extract_destination(query: str):
    prompt = f"""
    Extract only the single nearest major city name for weather lookup (not a country, desert, mountain, or region).

    Query:
    {query}

    Return only the city name.
    """
    try:
        response = llm.invoke(prompt)
        city = response.content.strip()
        return city or query.split(",")[0].strip()[:50]
    except Exception:
        return query.split(",")[0].strip()[:50]


async def main():
    tools = await client.get_tools()
    print("\nAvailable MCP Tools:\n")
    for tool in tools:
        print(f" - {tool.name}")


if __name__ == "__main__":
    asyncio.run(main())