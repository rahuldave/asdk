// Example 8: Hooks for Auditing and Permission Control
// Intercepts tool execution to log activities and block dangerous commands.
// Run: npx tsx typescript/example8.ts

import { query } from "@anthropic-ai/claude-agent-sdk";
import type { HookCallback, PreToolUseHookInput } from "@anthropic-ai/claude-agent-sdk";

const auditLogger: HookCallback = async (input, toolUseId, { signal }) => {
  if (input.hook_event_name === "PreToolUse") {
    const preInput = input as PreToolUseHookInput;
    console.log(`[AUDIT] ${new Date().toISOString()} - ${preInput.tool_name}`);
  }
  return {};
};

const blockDangerousCommands: HookCallback = async (input, toolUseId, { signal }) => {
  if (input.hook_event_name === "PreToolUse") {
    const preInput = input as PreToolUseHookInput;
    if (preInput.tool_name === "Bash") {
      const command = (preInput.tool_input as any).command || "";
      if (command.includes("rm -rf") || command.includes("sudo")) {
        return {
          hookSpecificOutput: {
            hookEventName: "PreToolUse",
            permissionDecision: "deny",
            permissionDecisionReason: "Dangerous command blocked"
          }
        };
      }
    }
  }
  return {};
};

async function main() {
  for await (const message of query({
    prompt: "List the files in this directory using the Glob tool",
    options: {
      model: "haiku",
      allowedTools: ["Bash", "Glob"],
      maxTurns: 50,
      hooks: {
        PreToolUse: [
          { hooks: [auditLogger] },
          { matcher: "Bash", hooks: [blockDangerousCommands] }
        ]
      }
    }
  })) {
    if (message.type === "assistant") {
      for (const block of message.message.content) {
        if ("text" in block) {
          console.log(block.text);
        }
      }
    }

    if (message.type === "result") {
      console.log("\nDone:", message.subtype);
    }
  }
}

main();
