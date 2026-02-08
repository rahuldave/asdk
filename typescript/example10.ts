// Example 10: Cost Tracking
// Extracts usage and cost information including per-model breakdown.
// Run: npx tsx typescript/example10.ts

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
    if (message.type === "assistant") {
      for (const block of message.message.content) {
        if ("text" in block) {
          console.log(block.text);
        }
      }
    }

    if (message.type === "result" && message.subtype === "success") {
      console.log("\n--- Cost Report ---");
      console.log("Total cost:", message.total_cost_usd);
      console.log("Token usage:", JSON.stringify(message.usage, null, 2));

      if (message.modelUsage) {
        for (const [model, usage] of Object.entries(message.modelUsage)) {
          console.log(`${model}: $${(usage as any).costUSD?.toFixed(4) ?? "N/A"}`);
        }
      }
    }
  }
}

main();
