# Example 2: Message Stream Handler
# Demonstrates how to process different message types from the agent stream
# including system initialization, assistant responses, and final results.
# Run: uv run python python/example2.py

import asyncio
from claude_agent_sdk import (
    query, ClaudeAgentOptions,
    AssistantMessage, SystemMessage, ResultMessage,
    TextBlock, ToolUseBlock,
)

async def main():
    async for message in query(
        prompt="What files are in this directory?",
        options=ClaudeAgentOptions(
            model="haiku",
            allowed_tools=["Glob"],
            max_turns=10,
        ),
    ):
        if isinstance(message, SystemMessage):
            if message.subtype == "init":
                print("Session ID:", message.data.get("session_id"))
                print("Available tools:", message.data.get("tools"))

        elif isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print("Claude:", block.text)
                elif isinstance(block, ToolUseBlock):
                    print("Tool call:", block.name)

        elif isinstance(message, ResultMessage):
            print("Status:", message.subtype)
            print("Cost:", message.total_cost_usd)

asyncio.run(main())
