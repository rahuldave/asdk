# Example 9: Custom MCP Server with Tools
# Creates a custom Model Context Protocol server defining specialized tools.
# Run: uv run python python/example9.py

import asyncio
import random
from claude_agent_sdk import (
    query, ClaudeAgentOptions,
    tool, create_sdk_mcp_server,
    AssistantMessage, ResultMessage,
    TextBlock,
)

@tool("analyze_complexity", "Calculate cyclomatic complexity for a file", {"filePath": str})
async def analyze_complexity(args):
    complexity = random.randint(1, 20)
    return {
        "content": [
            {"type": "text", "text": f"Cyclomatic complexity for {args['filePath']}: {complexity}"}
        ]
    }

custom_server = create_sdk_mcp_server(
    name="code-metrics",
    version="1.0.0",
    tools=[analyze_complexity],
)

async def analyze_code(file_path: str):
    async for message in query(
        prompt=f"Analyze the complexity of {file_path}",
        options=ClaudeAgentOptions(
            model="haiku",
            mcp_servers={"code-metrics": custom_server},
            allowed_tools=["Read", "mcp__code-metrics__analyze_complexity"],
            max_turns=50,
        ),
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)

        if isinstance(message, ResultMessage):
            print("Done:", message.subtype)

asyncio.run(analyze_code("./python/example1.py"))
