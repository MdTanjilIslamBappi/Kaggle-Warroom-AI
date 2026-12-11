import asyncio
import sys

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


async def main():
    server = StdioServerParameters(
        command=sys.executable,
        args=["server.py"],
        cwd="/home/buraqbee/kaggle-mcp",
    )

    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("TOOLS:")
            for tool in tools.tools:
                print(f"- {tool.name}")

            result = await session.call_tool(
                "kaggle_job_status",
                {"kernel": "tanjil360/claude-gpu-test"},
            )

            print("\nRESULT:")
            for item in result.content:
                if hasattr(item, "text"):
                    print(item.text)


if __name__ == "__main__":
    asyncio.run(main())
