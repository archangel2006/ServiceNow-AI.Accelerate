import { NVDA_MEMO, ANALYST_CHIPS } from "./data";

/* ------------------------------------------------------------------ */
/*  CANNED AGENT RESPONSES (fresh research — full trace)                */
/* ------------------------------------------------------------------ */
export function buildResponse(key, text) {
  if (key === "nvda_thesis") {
    return {
      steps: [
        "Classifying intent: company deep dive",
        "Retrieving 10-K, 10-Q and earnings transcripts (RAG)",
        "Fetching live market data",
        "Calculating valuation and profitability ratios",
        "Comparing NVIDIA vs. AMD, Intel",
        "Drafting investment memo",
      ],
      output: { type: "memo", data: { ...NVDA_MEMO } },
      followUps: [
        { label: "Compare NVIDIA and AMD", key: "compare" },
        { label: "Summarize NVIDIA's latest earnings call", key: "earnings" },
        { label: "Submit for manager review", action: "submit" },
      ],
    };
  }
  if (key === "compare") {
    return {
      steps: [
        "Classifying intent: competitive comparison",
        "Fetching live market data for NVDA, AMD, INTC",
        "Calculating comparative ratios",
        "Generating comparison table",
      ],
      output: {
        type: "comparison",
        data: {
          title: "NVIDIA vs. AMD vs. Intel",
          rows: NVDA_MEMO.comparison,
          note:
            "NVIDIA leads on growth and margin. AMD trades at a richer multiple relative to growth. Intel lags on both fronts.",
        },
      },
      followUps: [
        { label: "Should we invest in NVIDIA for the next 5 years?", key: "nvda_thesis" },
        { label: "What's AMD's current P/E vs. the sector average?", key: "amd_pe" },
        { label: "Summarize NVIDIA's latest earnings call", key: "earnings" },
      ],
    };
  }
  if (key === "amd_pe") {
    return {
      steps: [
        "Classifying intent: single metric lookup",
        "Fetching live market data for AMD",
        "Calculating P/E vs. semiconductor sector average",
      ],
      output: {
        type: "metric",
        data: {
          label: "AMD, P/E (TTM)",
          value: "112.4x",
          sub: "Sector average (semis): 41.8x",
          tone: "amber",
          note: "AMD trades well above the sector average, pricing in significant AI accelerator share gains that have not yet shown up in reported revenue.",
        },
      },
      followUps: [
        { label: "Compare NVIDIA and AMD", key: "compare" },
        { label: "Should we invest in NVIDIA for the next 5 years?", key: "nvda_thesis" },
        { label: "Summarize NVIDIA's latest earnings call", key: "earnings" },
      ],
    };
  }
  if (key === "earnings") {
    return {
      steps: [
        "Classifying intent: document summarization",
        "Retrieving latest earnings call transcript (RAG)",
        "Synthesizing key points",
      ],
      output: {
        type: "text",
        data: {
          title: "NVIDIA, Q1 FY2027 Earnings Call Summary",
          body:
            "Management reiterated strong data center demand, citing multi-quarter order visibility from hyperscale customers. Gross margin guidance held near 75%, with commentary flagging tight supply on next generation accelerators. Leadership addressed export policy questions directly, noting the China contribution is now a smaller share of total revenue than in prior cycles.",
          citations: ["Q1 FY2027 Earnings Call Transcript", "CFO Commentary, Investor Relations"],
        },
      },
      followUps: [
        { label: "Compare NVIDIA and AMD", key: "compare" },
        { label: "Should we invest in NVIDIA for the next 5 years?", key: "nvda_thesis" },
        { label: "What's AMD's current P/E vs. the sector average?", key: "amd_pe" },
      ],
    };
  }
  return {
    steps: ["Classifying intent", "Retrieving sample data (demo mode)", "Drafting response"],
    output: {
      type: "text",
      data: {
        title: "Demo response",
        body:
          "This prototype runs on fixed sample data. Try one of the suggested questions below, or ask about NVIDIA, AMD, or Intel to see the full agent workflow.",
        citations: [],
      },
    },
    followUps: ANALYST_CHIPS,
  };
}

/* ------------------------------------------------------------------ */
/*  GENERIC CHAT ENGINE (fresh research — full tool trace)              */
/* ------------------------------------------------------------------ */
export function askInto(setFn, text, key) {
  const resp = buildResponse(key, text);
  const userMsg = { id: Date.now() + Math.random(), role: "user", text };
  const agentMsg = {
    id: Date.now() + Math.random() + 1,
    role: "agent",
    steps: resp.steps,
    activeIndex: 0,
    done: false,
    output: null,
    finalOutput: resp.output,
    followUps: resp.followUps,
  };
  setFn((prev) => [...prev, userMsg, agentMsg]);
  stepTraceGeneric(setFn, agentMsg.id, resp.steps.length);
}

export function stepTraceGeneric(setFn, id, total) {
  let i = 0;
  const tick = () => {
    i += 1;
    setFn((prev) =>
      prev.map((m) =>
        m.id === id
          ? i >= total
            ? { ...m, activeIndex: total, done: true, output: m.finalOutput }
            : { ...m, activeIndex: i }
          : m
      )
    );
    if (i < total) setTimeout(tick, 550);
  };
  setTimeout(tick, 450);
}

/* Memory-check-first pattern for memo follow-ups: every follow-up first
   runs a cheap check_memo() step against the session's own context. If the
   manager's question is already covered (inMemory: true), the trace stops
   there and no research tools are re-invoked. Only a genuine miss falls
   through to the extra tool(s) the answer actually needs. */
export function askMemoFollowUp(setFn, item) {
  const steps = item.inMemory
    ? ["check_memo(\"session context\")", "Found in memo context — answering directly, no tools re-invoked"]
    : ["check_memo(\"session context\")", "Not covered in memo context", ...(item.extraSteps || []), "Synthesizing answer"];
  const userMsg = { id: Date.now() + Math.random(), role: "user", text: item.q };
  const agentMsg = {
    id: Date.now() + Math.random() + 1,
    role: "agent",
    steps,
    activeIndex: 0,
    done: false,
    output: null,
    finalOutput: { type: "text", data: { title: null, body: item.a, citations: [] } },
    followUps: null,
  };
  setFn((prev) => [...prev, userMsg, agentMsg]);
  stepTraceGeneric(setFn, agentMsg.id, steps.length);
}

export function askManagerFollowUp(setFn, item) {
  // Build a richer trace for manager-initiated follow-ups that require
  // external tools when the memo doesn't already contain the answer.
  const base = ["check_memo(\"session context\")"];
  const steps = item.inMemory
    ? [...base, "Found in memo context — answering directly, no tools re-invoked"]
    : [
        ...base,
        "Not covered in memo context",
        ...(item.extraSteps && item.extraSteps.length ? item.extraSteps : [
          `search_docs("${(item.q || item.label || '').replace(/\"/g, '\\"')}")`,
          "fetch_live_market_data()",
          "run_sensitivity_and_recalc()",
        ]),
        "Synthesizing answer",
      ];

  const userMsg = { id: Date.now() + Math.random(), role: "user", text: item.q || item.label };
  const agentMsg = {
    id: Date.now() + Math.random() + 1,
    role: "agent",
    steps,
    activeIndex: 0,
    done: false,
    output: null,
    finalOutput: { type: "text", data: { title: null, body: item.a || "No data available", citations: [] } },
    followUps: null,
  };
  setFn((prev) => [...prev, userMsg, agentMsg]);
  stepTraceGeneric(setFn, agentMsg.id, steps.length);
}

export function memoFreeAskInto(setFn, text) {
  const steps = ["check_memo(\"session context\")", "Not covered in memo context", "search_docs(\"related filings and transcripts\")", "Synthesizing answer"];
  const userMsg = { id: Date.now() + Math.random(), role: "user", text };
  const agentMsg = {
    id: Date.now() + Math.random() + 1,
    role: "agent",
    steps,
    activeIndex: 0,
    done: false,
    output: null,
    finalOutput: {
      type: "text",
      data: {
        title: null,
        body: "Based on the memo and underlying filings, the current evidence does not materially change once you factor that in. Flag it in committee discussion if new data emerges next quarter.",
        citations: [],
      },
    },
    followUps: null,
  };
  setFn((prev) => [...prev, userMsg, agentMsg]);
  stepTraceGeneric(setFn, agentMsg.id, steps.length);
}
