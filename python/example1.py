# Example 1: Basic Agent Query
# Simple agent that lists files in a directory using Glob and Read tools.
# Run: uv run python python/example1.py

import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, ResultMessage, TextBlock

async def main():
    async for message in query(
        prompt="What files are in this directory?",
        options=ClaudeAgentOptions(
            model="opus",
            allowed_tools=["Glob", "Read"],
            max_turns=250,
        ),
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)

        if isinstance(message, ResultMessage):
            print("\nDone:", message.subtype)

asyncio.run(main())
