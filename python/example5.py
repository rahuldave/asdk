# Example 5: Custom Permission Handler
# Implements fine-grained control over which tools can be executed,
# allowing read operations while blocking dangerous commands.
# Run: uv run python python/example5.py

import asyncio
from claude_agent_sdk import (
    query, ClaudeAgentOptions,
    AssistantMessage, ResultMessage,
    TextBlock, ToolUseBlock,
    PermissionResultAllow, PermissionResultDeny, ToolPermissionContext,
)

async def can_use_tool(tool_name: str, tool_input: dict, context: ToolPermissionContext):
    # Allow all read operations
    if tool_name in ["Read", "Glob", "Grep"]:
        return PermissionResultAllow(updated_input=tool_input)

    # Block writes to certain files
    if tool_name == "Write" and ".env" in tool_input.get("file_path", ""):
        return PermissionResultDeny(message="Cannot modify .env files")

    # Allow everything else
    return PermissionResultAllow(updated_input=tool_input)

async def main():
    # When using can_use_tool, the prompt must be an async iterable
    async def prompt_stream():
        yield {
            "type": "user",
            "message": {
                "role": "user",
                "content": "List the files in this directory, then try to write a file called test.env",
            },
        }

    async for message in query(
        prompt=prompt_stream(),
        options=ClaudeAgentOptions(
            model="haiku",
            allowed_tools=["Glob", "Read", "Write"],
            max_turns=10,
            can_use_tool=can_use_tool,
        ),
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)
                elif isinstance(block, ToolUseBlock):
                    print(f"Tool call: {block.name}")

        if isinstance(message, ResultMessage):
            print("\nStatus:", message.subtype)

asyncio.run(main())
