import asyncio
from time import time

from mcp import stdio_client, StdioServerParameters
from strands import Agent
from strands.tools.mcp import MCPClient
from strands.models.bedrock import BedrockModel
from strands_tools import file_write, file_read
import os

os.environ["BYPASS_TOOL_CONSENT"] = "true"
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
        screenshots_folder = f"screenshots-{int(time())}"
        os.makedirs(screenshots_folder, exist_ok=True)

        agent = Agent(
            tools=[*tools, file_write, file_read],
            model=model,
            system_prompt=f"""
            you will be provided instructions to test localhost:4200, you need to cover all tests in the instructions using the tools provided to you, and take screenshots for all the tests you perform in {screenshots_folder}/, in the end you need to generate a html report named report.html (overwrite if exists) with all screenshots you took and a description of the tests you performed, make sure to cover all the tests in the instructions, and make sure to use the tools correctly to perform the tests. Close the browser after performing all the tests. if you ever get stuck on a page doing the same thing for more than 2 times, take a screenshot, analyze the screenshot and try again, YOU NEED TO THINK AND ACT LIKE A USER. after login the website saves session so you wont be able to navigate to /login, for going back to login click the logout button. IF BY DEFAULT YOU ARE IN /users/** or /admin/** then CLICK THE LOGOUT BUTTON TO GO BACK TO LOGIN PAGE
            """,
            # conversation_manager=None
        )
        tests = open("test_instructions.txt").read()

        async for chunk in agent.stream_async(
            tests
        ):
            if chunk.get("content"):
                print(chunk["content"], end="", flush=True)


def main():
    asyncio.run(run())


if __name__ == "__main__":
    main()