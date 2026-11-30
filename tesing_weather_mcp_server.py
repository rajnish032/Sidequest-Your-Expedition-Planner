import os
import sys
from dotenv import load_dotenv
import asyncio

from langchain_mcp_adapters.client import MultiServerMCPClient
load_dotenv(override=True)

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

weather_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "custom_weather_mcp_server.py")

client = MultiServerMCPClient(
    {
        "weather": {
            "transport": "stdio",
            "command": sys.executable,
            "args": [
                weather_script
            ],
            "env": {
                "OPENWEATHER_API_KEY": OPENWEATHER_API_KEY or ""
            }
        }
    }
)

async def main():
    print("Loading tools...")
    tools = await client.get_tools()
    print("Tools loaded!")
    for tool in tools:
        print(tool.name)

if __name__ == "__main__":
    asyncio.run(main())
