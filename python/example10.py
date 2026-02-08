# Example 10: Cost Tracking
# Extracts usage and cost information including per-model breakdown.
# Run: uv run python python/example10.py

import asyncio
import json
from claude_agent_sdk import (
    query, ClaudeAgentOptions,
    AssistantMessage, ResultMessage,
    TextBlock,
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
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)

        if isinstance(message, ResultMessage) and message.subtype == "success":
            print("\n--- Cost Report ---")
            print("Total cost:", message.total_cost_usd)
            print("Token usage:", json.dumps(message.usage, indent=2))

asyncio.run(main())
