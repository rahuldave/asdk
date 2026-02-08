// Example 7: Session Management
// Demonstrates capturing and resuming sessions for multi-turn conversations.
// Run: npx tsx typescript/example7.ts

import { query } from "@anthropic-ai/claude-agent-sdk";

async function interactiveReview() {
  let sessionId: string | undefined;

  // Initial review
  console.log("=== Initial Query ===");
  for await (const message of query({
    prompt: "Review this codebase and identify the top 3 issues",
    options: {
      model: "opus",
      allowedTools: ["Read", "Glob", "Grep"],
      permissionMode: "bypassPermissions",
      maxTurns: 250
    }
  })) {
    if (message.type === "system" && message.subtype === "init") {
      sessionId = message.session_id;
      console.log("Session ID:", sessionId);
    }

    if (message.type === "assistant") {
      for (const block of message.message.content) {
        if ("text" in block) {
          console.log(block.text);
        }
      }
    }

    if (message.type === "result") {
      console.log("\nFirst query done:", message.subtype);
    }
  }

  // Follow-up question using same session
  if (sessionId) {
    console.log("\n=== Follow-up Query (same session) ===");
    for await (const message of query({
      prompt: "Now show me how to fix the most critical issue",
      options: {
        resume: sessionId,
        allowedTools: ["Read", "Glob", "Grep"],
        maxTurns: 250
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
        console.log("\nFollow-up done:", message.subtype);
      }
    }
  }
}

interactiveReview();
