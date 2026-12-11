import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Load the Groq API key from the .env file beside this script.
load_dotenv(Path(__file__).with_name(".env"))
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing. Add it to the .env file.")

llm = Groq(api_key=api_key)
MODEL = "openai/gpt-oss-20b"

SYSTEM_PROMPT = """You are an HR Operations Assistant for a sample organization.
Use the available MCP tools whenever the user asks for employee information,
leave balances, leave policies, leave applications, or application status.
Ask for any required missing details instead of guessing them. Employee IDs are
required for employee-specific operations. Never invent employee records,
leave balances, application IDs, or policy details. Clearly say that a leave
request is Pending after submission; never claim that it has been approved.
The data and policies are demonstration data, not an official company's HR records.
Keep responses clear and concise."""


async def main():
    # Configure the MCP Server process.
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("server.py"))],
    )

    # Connect MCP Client with MCP Server.
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("Connected to HR MCP Server")

            # Discover available MCP tools.
            tools = await session.list_tools()
            print("Available Tools:")
            for tool in tools.tools:
                print("-", tool.name)

            # Convert MCP tools into Groq function-calling format.
            groq_tools = [
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.inputSchema,
                    },
                }
                for tool in tools.tools
            ]

            print("\nHR Operations Assistant Ready! Type 'exit' to quit.\n")

            while True:
                question = input("You: ").strip()
                if question.lower() in {"exit", "quit"}:
                    print("Assistant: Goodbye!")
                    break
                if not question:
                    continue

                messages = [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": question},
                ]

                # Allow the model to request tools, then return tool results to it.
                for _ in range(5):
                    response = llm.chat.completions.create(
                        model=MODEL,
                        messages=messages,
                        tools=groq_tools,
                        tool_choice="auto",
                    )
                    message = response.choices[0].message

                    if not message.tool_calls:
                        print("Assistant:", message.content or "I couldn't generate a response.")
                        break

                    messages.append(message.model_dump(exclude_none=True))

                    for call in message.tool_calls:
                        tool_name = call.function.name
                        arguments = json.loads(call.function.arguments)
                        print(f"[Calling MCP tool: {tool_name}]")

                        result = await session.call_tool(tool_name, arguments=arguments)
                        tool_result = "\n".join(
                            item.text for item in result.content if hasattr(item, "text")
                        )

                        messages.append({
                            "role": "tool",
                            "tool_call_id": call.id,
                            "content": tool_result or "The tool returned no text.",
                        })
                else:
                    print("Assistant: I reached the tool-call limit for this question. Please try a simpler request.")


if __name__ == "__main__":
    asyncio.run(main())