/*  API SERVICE — calls POST /chat/research on the analyst backend     */


const BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// Send an analyst question to the backend.
export async function sendAnalystMessage(
  message,
  sessionId = "default",
  memoId = null
) {
  const res = await fetch(`${BASE_URL}/chat/research`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      session_id: sessionId,
      message,
      memo_id: memoId,
    }),
  });

  if (!res.ok) {
    const detail = await res.text();
    console.error("BACKEND 422:", detail);
    throw new Error(`Request failed (${res.status}). Please try again.`);
  }

  return res.json();
}

// Convert backend trace steps into safe, readable UI text.
export function formatTrace(rawTrace) {
  if (!rawTrace || rawTrace.length === 0) {
    return [];
  }

  const lines = ["Routing as analyst"];

  for (const step of rawTrace) {
    const tool = step.tool || "";
    const input = step.input || {};
    const output = step.output || {};

    if (tool === "classify_intent") {
      const intent =
        typeof step.output === "string"
          ? step.output
          : step.output?.intent || step.output;

      if (intent) {
        lines.push(
          `Classified intent: ${intent.toString().replace(/_/g, " ")}`
        );
      }
    } else if (tool === "extract_tickers") {
      const tickers = Array.isArray(step.output) ? step.output : [];

      if (tickers.length) {
        lines.push(`Resolved ticker: ${tickers.join(", ")}`);
      }
    } else if (tool === "fetch_market_data") {
      const tickers = Object.keys(output);

      lines.push(
        `Tool: fetch_market_data${tickers.length ? ` (${tickers.join(", ")})` : ""
        }`
      );
    } else if (tool === "calculate_financial_ratios") {
      const ticker = input.ticker || "";

      lines.push(
        `Tool: financial_ratios${ticker ? ` (${ticker})` : ""}`
      );
    } else if (tool === "compare_companies") {
      const tickers = input.tickers || [];

      lines.push(
        `Tool: compare_companies${tickers.length ? ` (${tickers.join(" vs ")})` : ""
        }`
      );
    } else if (tool === "search_docs") {
      const count = Array.isArray(output)
        ? output.length
        : output?.docs?.length;

      lines.push(
        `Tool: search_docs${count != null
          ? ` — ${count} document${count !== 1 ? "s" : ""} retrieved`
          : ""
        }`
      );
    } else if (tool === "synthesize_memo") {
      lines.push("Synthesizing investment memo");
    } else if (tool === "check_memo") {
      lines.push("Checking memo context");
    } else if (tool === "decision") {
      const decision =
        typeof step.output === "string" ? step.output : "";

      if (decision) {
        lines.push(decision);
      }
    }
  }

  return lines;
}