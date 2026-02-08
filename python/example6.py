# Example 6: Comprehensive Review with Subagents
# Uses specialized subagents for security analysis and test coverage evaluation.
# Run: uv run python python/example6.py

import asyncio
from claude_agent_sdk import (
    query, ClaudeAgentOptions, AgentDefinition,
    AssistantMessage, TextBlock, ToolUseBlock,
)

async def comprehensive_review(directory: str):
    async for message in query(
        prompt=f"""Perform a comprehensive code review of {directory}.
Use the security-reviewer for security issues and test-analyzer for test coverage.""",
        options=ClaudeAgentOptions(
            model="opus",
            allowed_tools=["Read", "Glob", "Grep", "Task"],
            permission_mode="bypassPermissions",
            max_turns=250,
            agents={
                "security-reviewer": AgentDefinition(
                    description="Security specialist for vulnerability detection",
                    prompt="""You are a security expert. Focus on:
- SQL injection, XSS, CSRF vulnerabilities
- Exposed credentials and secrets
- Insecure data handling
- Authentication/authorization issues""",
                    tools=["Read", "Grep", "Glob"],
                    model="sonnet",
                ),
                "test-analyzer": AgentDefinition(
                    description="Test coverage and quality analyzer",
                    prompt="""You are a testing expert. Analyze:
- Test coverage gaps
- Missing edge cases
- Test quality and reliability
- Suggestions for additional tests""",
                    tools=["Read", "Grep", "Glob"],
                    model="haiku",
                ),
            },
        ),
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)
                elif isinstance(block, ToolUseBlock) and block.name == "Task":
                    print(f"\n🤖 Delegating to: {block.input.get('subagent_type')}")

asyncio.run(comprehensive_review("."))
