# Example 3: Code Review Agent
# Analyzes a codebase for bugs, security issues, and performance problems.
# Run: uv run python python/example3.py

import asyncio
from claude_agent_sdk import (
    query, ClaudeAgentOptions,
    AssistantMessage, ResultMessage,
    TextBlock, ToolUseBlock,
)

async def review_code(directory: str):
    print(f"\n🔍 Starting code review for: {directory}\n")

    async for message in query(
        prompt=f"""Review the code in {directory} for:
1. Bugs and potential crashes
2. Security vulnerabilities
3. Performance issues
4. Code quality improvements

Be specific about file names and line numbers.""",
        options=ClaudeAgentOptions(
            model="opus",
            allowed_tools=["Read", "Glob", "Grep"],
            permission_mode="bypassPermissions",
            max_turns=250,
        ),
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)
                elif isinstance(block, ToolUseBlock):
                    print(f"\n📁 Using {block.name}...")

        if isinstance(message, ResultMessage):
            if message.subtype == "success":
                print(f"\n✅ Review complete! Cost: ${message.total_cost_usd:.4f}")
            else:
                print(f"\n❌ Review failed: {message.subtype}")

asyncio.run(review_code("."))
