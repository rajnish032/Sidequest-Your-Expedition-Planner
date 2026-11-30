import os
import sys
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
import asyncio

load_dotenv(override=True)

AVIATION_STACK_API_KEY = os.getenv("AVIATIONSTACK_API_KEY")

client = MultiServerMCPClient(
    {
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
        }
    }
)

async def main():
    tools = await client.get_tools()
    print("\nAvailable Tools:\n")
    for tool in tools:
        print(tool.name)

if __name__ == "__main__":
    asyncio.run(main())
