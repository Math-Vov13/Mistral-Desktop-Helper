#!/usr/bin/env python
import asyncio
import os, dotenv
from typing import Any

from utils.HistoryClass import History

from mistralai import FunctionCallEvent, Mistral, ResponseDoneEvent, ResponseStartedEvent
from mistralai.extra.run.context import RunContext, RunResult
from mcp import StdioServerParameters
from mistralai.extra.mcp.stdio import MCPClientSTDIO
from pathlib import Path
from pydantic import BaseModel



dotenv.load_dotenv()
# Set the current working directory and model to use
cwd = Path(__file__).parent

API_KEY = os.environ["MISTRAL_API_KEY"]
AGENT_ID = os.environ["AGENT_ID"]
CODE_MODEL = "devstral-medium-latest"



#---- MCP Server parameters
# System files
server_params = StdioServerParameters(
    command="python",
    args=[str((cwd / "mcp-servers" / "server_files.py").resolve())],
    env=None,
)

# System shell
server_params_shell = StdioServerParameters(
    command="python",
    args=[str((cwd / "mcp-servers" / "server_shell.py").resolve())],
    env=None,
)

# HTTP requests
server_params_http = StdioServerParameters(
    command="python",
    args=[str((cwd / "mcp-servers" / "server_http.py").resolve())],
    env=None,
)


class ToolCallsModel(BaseModel):
    name: str
    arguments: str
    executed: bool = False


async def get_os_env() -> dict[str, Any]:
    """Get the current OS environment variables as a dictionary."""
    return {
        "OS_NAME": os.name,
        "HOST NAME": "DESKTOP-1C70GVE",
        "CWD": str(cwd),
        "OS": "Microsoft Windows 10 Professionnel 10.0.19045 N/A build 19045",
        "ENV": dict(os.environ),
        "Python Packages": "uv",
        "Js/Ts Packages": "pnpm",
    }


async def main() -> None:
    print("Starting Mistral Desktop Helper...\n\n\n")
    # Initialize the Mistral client with your API key
    client = Mistral(API_KEY)
    # agent = await client.beta.agents.create_async(
    #     model=CODE_MODEL, name="Software Engineer Agent", instructions=open(str((cwd / "PROMPT.md").resolve())).read(),
    #     tools=None,  # Use the tools defined in the MCP servers
    # )
    # print("Agent created with ID:", agent.id)


    # Create a run context for the agent
    async with RunContext(
        agent_id=AGENT_ID,
        continue_on_fn_error=True,
    ) as run_ctx:
        history = History([{"role": "user", "content": "You are a helpful assistant that helps the user to create software projects. You can use the available tools to create files, read files, write code, and execute shell commands. Always think step by step and plan before acting. User laptop environment: " + str(await get_os_env())}, {"role": "assistant", "content": "Hello! I'm here to help you create software projects. Please provide your instructions or let me know what you'd like to do."}])
        ask_tool = True

        mcp_client = MCPClientSTDIO(stdio_params=server_params)
        await run_ctx.register_mcp_client(mcp_client=mcp_client)

        # Accept or not shell command execution
        response = input("WARNING: Do you allow the agent to execute shell commands on your system? (y/n) [n]: ")
        if response.lower() == "y":
            mcp_client_shell = MCPClientSTDIO(stdio_params=server_params_shell)
            await run_ctx.register_mcp_client(mcp_client=mcp_client_shell)
            print("> (y) Shell command execution allowed.", end="\n\n")
        else:
            print("> (n) Shell command execution NOT allowed.", end="\n\n")

        # Accept or not HTTP request execution
        response = input("WARNING: Do you allow the agent to execute HTTP requests on your system? (y/n) [n]: ")
        if response.lower() == "y":
            mcp_client_http = MCPClientSTDIO(stdio_params=server_params_http)
            await run_ctx.register_mcp_client(mcp_client=mcp_client_http)
            print("> (y) HTTP request execution allowed.", end="\n\n")
        else:
            print("> (n) HTTP request execution NOT allowed.", end="\n\n")

        # Print the registered tools
        print("Registered tools:")
        for i in run_ctx.get_tools():
            print(f" - {i.function.name}: ({i.function.description})")

        # Ask if the user wants to be prompted when a tool is called
        print("\n")
        response = input("Do you want to be asked when a tool is called? (y/n) [y]: ")
        if response.lower() == "n":
            ask_tool = False
            print("> (n) You will NOT be asked when a tool is called.", end="\n")
        else:
            print("> (y) You will be asked when a tool is called.", end="\n")

        ### START THE CHAT LOOP
        print("\n")
        print("--------------------------------")
        print("\nYou can start chatting with the agent now and create your best projects! Type your instructions below:")
        print("Type 'exit', 'quit' or 'stop' to end the chat.\n")

        while True:
            print("\n\n")
            user_input = input("> ")
            if user_input.lower() == "stop" or user_input.lower() == "exit" or user_input.lower() == "quit":
                print("Exiting chat.")
                break

            history.append(user_input, role="user")

            # Stream the agent's responses
            events = await client.beta.conversations.run_stream_async(
                run_ctx=run_ctx,
                inputs=history.History,
            )

            # Process the streamed events
            complete_response = ""
            tool_calls: dict[str, ToolCallsModel] = {}
            run_result = None
            async for event in events:
                if isinstance(event, RunResult):
                    run_result = event

                else:
                    #print("event:", event.event)
                    if isinstance(event.data, ResponseStartedEvent):
                        continue

                    if event.event == "function.result":
                        if event.data.id and tool_calls.get(event.data.id, None) is not None:
                            tool_calls[event.data.id].executed = True
                            print(f"\n+ Tool '{tool_calls[event.data.id].name}' executed successfully.")
                        continue

                    if isinstance(event.data, FunctionCallEvent):
                        if event.data.id:
                            if tool_calls.get(event.data.id, None) is None:
                                tool_calls[event.data.id] = ToolCallsModel(
                                    name=event.data.name,
                                    arguments="",
                                )

                            tool_calls[event.data.id].arguments += event.data.arguments
                        continue

                    if isinstance(event.data, ResponseDoneEvent):
                        print("\n\n--- Tool calls detected ---")
                        tool_rejected = False
                        for i, v in tool_calls.items():
                            if v.executed: continue
                            print(f"\n|> The agent called the tool '{v.name}' with arguments {v.arguments}")
                            v.executed = True

                            if ask_tool:
                                confirm = input("Do you want to allow this Tool? (y/n) [y]: ")
                                if confirm.lower() == "n":
                                    print("\n- Tool call denied by user.")
                                    tool_rejected = True
                                    complete_response += f"\n[Tool call to '{v.name}' denied by user.]\n"
                                    continue
                            print(f"\n+ Tool execution allowed '{v.name}'...")
                        
                        print("\n")
                        if tool_rejected:
                            break
                        continue

                    complete_response += event.data.content
                    print(event.data.content, end="", flush=True)

            tool_calls.clear()

            print("\n--- Run complete ---\n")
            history.append(complete_response, role="assistant")

            if not run_result:
                raise RuntimeError("No run result found")

            # Print the results
            print("All run entries:")
            for entry in run_result.output_entries:
                print(f"{entry}")

if __name__ == "__main__":
    asyncio.run(main())