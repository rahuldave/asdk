// Example 5: Custom Permission Handler
// Implements fine-grained control over which tools can be executed,
// allowing read operations while blocking dangerous commands.
// Run: npx tsx typescript/example5.ts

import { query } from "@anthropic-ai/claude-agent-sdk";

async function main() {
  for await (const message of query({
    prompt: "List the files in this directory, then try to write a file called test.env",
    options: {
      model: "haiku",
      allowedTools: ["Glob", "Read", "Write"],
      maxTurns: 10,
      canUseTool: async (toolName, input) => {
        // Allow all read operations
        if (["Read", "Glob", "Grep"].includes(toolName)) {
          return { behavior: "allow", updatedInput: input };
        }

        // Block writes to certain files
        if (toolName === "Write" && (input as any).file_path?.includes(".env")) {
          return { behavior: "deny", message: "Cannot modify .env files" };
        }

        // Allow everything else
        return { behavior: "allow", updatedInput: input };
      }
    }
  })) {
    if (message.type === "assistant") {
      for (const block of message.message.content) {
        if ("text" in block) {
          console.log(block.text);
        } else if ("name" in block) {
          console.log(`Tool call: ${block.name}`);
        }
      }
    }

    if (message.type === "result") {
      console.log("\nStatus:", message.subtype);
    }
  }
}

main();
