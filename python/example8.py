# Example 8: Hooks for Auditing and Permission Control
# Intercepts tool execution to log activities and block dangerous commands.
# Run: uv run python python/example8.py

import asyncio
from datetime import datetime, timezone
from claude_agent_sdk import (
    query, ClaudeAgentOptions,
    AssistantMessage, ResultMessage,
    TextBlock,
    HookInput, HookContext, HookMatcher,
    PreToolUseHookInput,
)

async def audit_logger(
    input: HookInput, tool_use_id: str | None, context: HookContext
) -> dict:
    if input["hook_event_name"] == "PreToolUse":
        pre_input: PreToolUseHookInput = input  # type: ignore
        print(f"[AUDIT] {datetime.now(timezone.utc).isoformat()} - {pre_input['tool_name']}")
    return {}

async def block_dangerous_commands(
    input: HookInput, tool_use_id: str | None, context: HookContext
) -> dict:
    if input["hook_event_name"] == "PreToolUse":
        pre_input: PreToolUseHookInput = input  # type: ignore
        if pre_input["tool_name"] == "Bash":
            command = pre_input["tool_input"].get("command", "")
            if "rm -rf" in command or "sudo" in command:
                return {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": "Dangerous command blocked",
                    }
                }
    return {}

async def main():
    async for message in query(
        prompt="List the files in this directory using the Glob tool",
        options=ClaudeAgentOptions(
            model="haiku",
            allowed_tools=["Bash", "Glob"],
            max_turns=50,
            hooks={
                "PreToolUse": [
                    HookMatcher(hooks=[audit_logger]),
                    HookMatcher(matcher="Bash", hooks=[block_dangerous_commands]),
                ],
            },
        ),
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)

        if isinstance(message, ResultMessage):
            print("\nDone:", message.subtype)

asyncio.run(main())
