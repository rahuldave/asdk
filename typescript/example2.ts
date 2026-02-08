// Example 2: Message Stream Handler
// Demonstrates how to process different message types from the agent stream
// including system initialization, assistant responses, and final results.
// Run: npx tsx typescript/example2.ts

import { query } from "@anthropic-ai/claude-agent-sdk";

async function main() {
  for await (const message of query({
    prompt: "What files are in this directory?",
    options: {
      model: "haiku",
      allowedTools: ["Glob"],
      maxTurns: 10
    }
  })) {
    switch (message.type) {
      case "system":
        if (message.subtype === "init") {
          console.log("Session ID:", message.session_id);
          console.log("Available tools:", message.tools);
        }
        break;

      case "assistant":
        for (const block of message.message.content) {
          if ("text" in block) {
            console.log("Claude:", block.text);
          } else if ("name" in block) {
            console.log("Tool call:", block.name);
          }
        }
        break;

      case "result":
        console.log("Status:", message.subtype);
        console.log("Cost:", message.total_cost_usd);
        break;
    }
  }
}

main();
