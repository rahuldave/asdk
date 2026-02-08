# Example 11: Production Code Review Agent
# Complete production-ready agent combining structured output, subagents,
# and comprehensive result formatting.
# Run: uv run python python/example11.py

import asyncio
import sys
from claude_agent_sdk import (
    query, ClaudeAgentOptions, AgentDefinition,
    AssistantMessage, ResultMessage,
    ToolUseBlock,
)

review_schema = {
    "type": "object",
    "properties": {
        "issues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "severity": {"type": "string", "enum": ["low", "medium", "high", "critical"]},
                    "category": {"type": "string", "enum": ["bug", "security", "performance", "style"]},
                    "file": {"type": "string"},
                    "line": {"type": "number"},
                    "description": {"type": "string"},
                    "suggestion": {"type": "string"},
                },
                "required": ["severity", "category", "file", "description"],
            },
        },
        "summary": {"type": "string"},
        "overallScore": {"type": "number"},
    },
    "required": ["issues", "summary", "overallScore"],
}

def get_tool_summary(block: ToolUseBlock) -> str:
    inp = block.input or {}
    match block.name:
        case "Read":
            return inp.get("file_path", "file")
        case "Glob":
            return inp.get("pattern", "pattern")
        case "Grep":
            return f'"{inp.get("pattern", "")}" in {inp.get("path", ".")}'
        case _:
            return ""

def print_results(result: dict):
    print(f"\n{'=' * 50}")
    print(f"📊 REVIEW RESULTS")
    print(f"{'=' * 50}\n")

    print(f"Score: {result['overallScore']}/100")
    print(f"Issues Found: {len(result['issues'])}\n")
    print(f"Summary: {result['summary']}\n")

    by_severity = {
        "critical": [i for i in result["issues"] if i["severity"] == "critical"],
        "high": [i for i in result["issues"] if i["severity"] == "high"],
        "medium": [i for i in result["issues"] if i["severity"] == "medium"],
        "low": [i for i in result["issues"] if i["severity"] == "low"],
    }

    icons = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}

    for severity, issues in by_severity.items():
        if not issues:
            continue

        print(f"\n{icons[severity]} {severity.upper()} ({len(issues)})")
        print("-" * 30)

        for issue in issues:
            location = f"{issue['file']}:{issue['line']}" if issue.get("line") else issue["file"]
            print(f"\n[{issue['category']}] {location}")
            print(f"  {issue['description']}")
            if issue.get("suggestion"):
                print(f"  💡 {issue['suggestion']}")

async def run_code_review(directory: str) -> dict | None:
    print(f"\n{'=' * 50}")
    print(f"🔍 Code Review Agent")
    print(f"📁 Directory: {directory}")
    print(f"{'=' * 50}\n")

    result = None

    async for message in query(
        prompt=f"""Perform a thorough code review of {directory}.

Analyze all source files for:
1. Bugs and potential runtime errors
2. Security vulnerabilities
3. Performance issues
4. Code quality and maintainability

Be specific with file paths and line numbers where possible.""",
        options=ClaudeAgentOptions(
            model="opus",
            allowed_tools=["Read", "Glob", "Grep", "Task"],
            permission_mode="bypassPermissions",
            max_turns=250,
            output_format={
                "type": "json_schema",
                "schema": review_schema,
            },
            agents={
                "security-scanner": AgentDefinition(
                    description="Deep security analysis for vulnerabilities",
                    prompt="""You are a security expert. Scan for:
- Injection vulnerabilities (SQL, XSS, command injection)
- Authentication and authorization flaws
- Sensitive data exposure
- Insecure dependencies""",
                    tools=["Read", "Grep", "Glob"],
                    model="sonnet",
                ),
            },
        ),
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, ToolUseBlock):
                    if block.name == "Task":
                        print(f"🤖 Delegating to: {block.input.get('subagent_type')}")
                    else:
                        print(f"📂 {block.name}: {get_tool_summary(block)}")

        if isinstance(message, ResultMessage):
            if message.subtype == "success" and message.structured_output:
                result = message.structured_output
                print(f"\n✅ Review complete! Cost: ${message.total_cost_usd:.4f}")
            else:
                print(f"\n❌ Review failed: {message.subtype}")

    return result

async def main():
    directory = sys.argv[1] if len(sys.argv) > 1 else "."
    result = await run_code_review(directory)
    if result:
        print_results(result)

asyncio.run(main())
