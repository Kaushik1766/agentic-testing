import asyncio

from mcp import stdio_client, StdioServerParameters
from strands import Agent
from strands.tools.mcp import MCPClient
from strands.models.bedrock import BedrockModel


async def run():
    stdio_mcp_client = MCPClient(lambda: stdio_client(
        StdioServerParameters(
            command="npx",
            args=[
                "-y",
                "@playwright/mcp@latest" 
            ]
        )
    ))

    with stdio_mcp_client:
        tools = stdio_mcp_client.list_tools_sync()

        model = BedrockModel(
            model_id="global.amazon.nova-2-lite-v1:0",
            streaming=True
        )

        agent = Agent(tools=tools, model=model)

        async for chunk in agent.stream_async(
            "open juet.ac.in and tell me whats the site about"
        ):
            if chunk.get("content"):
                print(chunk["content"], end="", flush=True)


def main():
    asyncio.run(run())


if __name__ == "__main__":
    main()