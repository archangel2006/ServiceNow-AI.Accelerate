import { sendAnalystMessage, formatTrace } from "./api";

/* ------------------------------------------------------------------ */
/*  ANALYST CHAT ENGINE — calls the real backend                        */
/*                                                                      */
/*  Public API (signatures unchanged so callers need zero edits):       */
/*    askInto(setFn, text, key)                                         */
/*                                                                      */
/*  Message shape written into state:                                   */
/*    { id, role:"agent", traceSteps:string[], loading:bool,            */
/*      output:{type:"text", data:{title, body, citations}},            */
/*      error:string|null, followUps:null }                             */
/*                                                                      */
/*  Notes:                                                              */
/*    - followUps and suggested questions are intentionally omitted.     */
/*    - The old canned buildResponse / stepTraceGeneric are removed.    */
/*    - Manager-only helpers (askMemoFollowUp etc.) are kept as stubs   */
/*      so no other import breaks.                                       */
/* ------------------------------------------------------------------ */

let _sessionCounter = 0;
function newSessionId() {
  return `session-${Date.now()}-${++_sessionCounter}`;
}

// Single session ID per page load — analyst workspace shares one session
const SESSION_ID = newSessionId();

/**
 * askInto — sends a message to the backend and updates chat state.
 *
 * @param {Function} setFn  — React state setter from useState([])
 * @param {string}   text   — the user's message
 * @param {*}        _key   — ignored (was used for canned responses; kept
 *                             for call-site compatibility)
 */
export async function askInto(setFn, text, _key) {
  const userId = Date.now() + Math.random();
  const agentId = userId + 1;

  // 1. Push user message + loading agent placeholder immediately
  const userMsg = { id: userId, role: "user", text };
  const loadingMsg = {
    id: agentId,
    role: "agent",
    traceSteps: [],
    loading: true,
    output: null,
    error: null,
    followUps: null,
  };
  setFn((prev) => [...prev, userMsg, loadingMsg]);

  try {
    // 2. Call backend
    const data = await sendAnalystMessage(text, SESSION_ID);

    // 3. Format trace — convert backend TraceStep[] → human-readable strings
    const traceSteps = formatTrace(data.trace, text);

    // 4. Build output — always "text" type; backend returns answer + citations
    const output = {
      type: "text",
      data: {
        title: null,
        body: data.answer || "No response received.",
        citations: data.citations || [],
      },
    };

    // 5. Resolve loading placeholder → finished agent message
    setFn((prev) =>
      prev.map((m) =>
        m.id === agentId
          ? { ...m, loading: false, traceSteps, output, error: null }
          : m
      )
    );
  } catch (err) {
    // 6. On error: show clean user-facing message, no stack trace
    const errorMessage =
      err?.message && !err.message.includes("fetch")
        ? err.message
        : "Could not reach the research service. Please check your connection and try again.";

    setFn((prev) =>
      prev.map((m) =>
        m.id === agentId
          ? { ...m, loading: false, traceSteps: [], output: null, error: errorMessage }
          : m
      )
    );
  }
}

/* ------------------------------------------------------------------ */
/*  LEGACY STUBS — kept so no existing import or call-site breaks       */
/*  These are manager/memo features not yet wired in this iteration.    */
/* ------------------------------------------------------------------ */
export function buildResponse() { return {}; }
export function stepTraceGeneric() {}
export function askMemoFollowUp() {}
export function askManagerFollowUp() {}
export function memoFreeAskInto() {}
