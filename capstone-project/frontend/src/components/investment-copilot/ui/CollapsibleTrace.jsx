"use client";

import { useState } from "react";
import { C } from "@/lib/investment-copilot/constants";
import { ChevronRight, CheckCircle2 } from "@/components/investment-copilot/icons";

/* ------------------------------------------------------------------ */
/*  COLLAPSIBLE ANALYST TRACE                                           */
/*                                                                      */
/*  Default: collapsed. Shows only high-level process steps from the    */
/*  formatted backend trace. Never shows raw payloads or debug data.    */
/* ------------------------------------------------------------------ */
export default function CollapsibleTrace({ steps, isLoading }) {
  const [open, setOpen] = useState(false);

  // While loading, show a compact inline indicator instead of the trace
  if (isLoading) {
    return (
      <div
        className="flex items-center gap-2 px-3 py-2 rounded-md text-xs mb-2"
        style={{ background: C.panel2, borderColor: C.lineSoft, border: `1px solid ${C.lineSoft}`, color: C.muted }}
      >
        <span
          className="inline-block w-3 h-3 rounded-full animate-pulse"
          style={{ background: C.teal }}
        />
        Analysing…
      </div>
    );
  }

  // No steps — don't render anything
  if (!steps || steps.length === 0) return null;

  return (
    <div className="mb-2 rounded-md border overflow-hidden" style={{ borderColor: C.lineSoft }}>
      {/* Toggle row */}
      <button
        onClick={() => setOpen((v) => !v)}
        className="w-full flex items-center justify-between px-3 py-2 text-xs transition-colors"
        style={{ background: C.panel2, color: C.muted }}
      >
        <span className="font-mono uppercase tracking-wider">
          {open ? "Hide analysis trace" : "View analysis trace"}
        </span>
        <ChevronRight
          size={13}
          style={{
            color: C.faint,
            transform: open ? "rotate(90deg)" : "rotate(0deg)",
            transition: "transform 0.15s",
          }}
        />
      </button>

      {/* Expanded body */}
      {open && (
        <div
          className="px-3 pb-3 pt-1 space-y-1.5"
          style={{ background: C.panel2 }}
        >
          {steps.map((step, i) => (
            <div key={i} className="flex items-start gap-2 text-xs" style={{ color: C.text }}>
              <CheckCircle2
                size={13}
                className="flex-shrink-0 mt-0.5"
                style={{ color: C.success }}
              />
              <span>{step}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
