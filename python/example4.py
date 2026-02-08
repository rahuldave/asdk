# Example 4: Structured Output with JSON Schema
# Returns code review results in structured JSON format with severity levels,
# categories, and specific file locations.
# Run: uv run python python/example4.py

import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage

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

async def review_code_structured(directory: str):
    async for message in query(
        prompt=f"Review the code in {directory}. Identify all issues.",
        options=ClaudeAgentOptions(
            model="opus",
            allowed_tools=["Read", "Glob", "Grep"],
            permission_mode="bypassPermissions",
            max_turns=250,
            output_format={
                "type": "json_schema",
                "schema": review_schema,
            },
        ),
    ):
        if isinstance(message, ResultMessage) and message.subtype == "success":
            review = message.structured_output

            print(f"\n📊 Code Review Results\n")
            print(f"Score: {review['overallScore']}/100")
            print(f"Summary: {review['summary']}\n")

            for issue in review["issues"]:
                icon = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}[issue["severity"]]
                line_str = f":{issue['line']}" if issue.get("line") else ""
                print(f"{icon} [{issue['category'].upper()}] {issue['file']}{line_str}")
                print(f"   {issue['description']}")
                if issue.get("suggestion"):
                    print(f"   💡 {issue['suggestion']}")
                print()

asyncio.run(review_code_structured("."))
