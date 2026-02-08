# Example 7: Session Management
# Demonstrates capturing and resuming sessions for multi-turn conversations.
# Run: uv run python python/example7.py

import asyncio
from claude_agent_sdk import (
    query, ClaudeAgentOptions,
    AssistantMessage, SystemMessage, ResultMessage,
    TextBlock,
)

async def interactive_review():
    session_id = None

    # Initial review
    print("=== Initial Query ===")
    async for message in query(
        prompt="Review this codebase and identify the top 3 issues",
        options=ClaudeAgentOptions(
            model="opus",
            allowed_tools=["Read", "Glob", "Grep"],
            permission_mode="bypassPermissions",
            max_turns=250,
        ),
    ):
        if isinstance(message, SystemMessage) and message.subtype == "init":
            session_id = message.data.get("session_id")
            print("Session ID:", session_id)

        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)

        if isinstance(message, ResultMessage):
            print("\nFirst query done:", message.subtype)

    # Follow-up question using same session
    if session_id:
        print("\n=== Follow-up Query (same session) ===")
        async for message in query(
            prompt="Now show me how to fix the most critical issue",
            options=ClaudeAgentOptions(
                resume=session_id,
                allowed_tools=["Read", "Glob", "Grep"],
                max_turns=250,
            ),
        ):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(block.text)

            if isinstance(message, ResultMessage):
                print("\nFollow-up done:", message.subtype)

asyncio.run(interactive_review())
