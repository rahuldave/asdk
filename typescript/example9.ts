// Example 9: Custom MCP Server with Tools
// Creates a custom Model Context Protocol server defining specialized tools.
// Run: npx tsx typescript/example9.ts

import { query, tool, createSdkMcpServer } from "@anthropic-ai/claude-agent-sdk";
import { z } from "zod";

const customServer = createSdkMcpServer({
  name: "code-metrics",
  version: "1.0.0",
  tools: [
    tool(
      "analyze_complexity",
      "Calculate cyclomatic complexity for a file",
      {
        filePath: z.string().describe("Path to the file to analyze")
      },
      async (args) => {
        const complexity = Math.floor(Math.random() * 20) + 1;

        return {
          content: [{
            type: "text" as const,
            text: `Cyclomatic complexity for ${args.filePath}: ${complexity}`
          }]
        };
      }
    )
  ]
});

async function analyzeCode(filePath: string) {
  for await (const message of query({
    prompt: `Analyze the complexity of ${filePath}`,
    options: {
      model: "haiku",
      mcpServers: {
        "code-metrics": customServer
      },
      allowedTools: ["Read", "mcp__code-metrics__analyze_complexity"],
      maxTurns: 50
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
      console.log("Done:", message.subtype);
    }
  }
}

analyzeCode("./typescript/example1.ts");
