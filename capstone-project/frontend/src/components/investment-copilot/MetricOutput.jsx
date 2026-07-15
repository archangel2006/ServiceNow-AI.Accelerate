"use client";

import { C } from "@/lib/investment-copilot/constants";

export default function MetricOutput({ data }) {
  const tone = data.tone === "amber" ? C.amber : C.teal;
  return (
    <div className="rounded-lg border p-4" style={{ borderColor: C.line, background: C.panel }}>
      <div className="text-xs uppercase tracking-wider font-mono mb-1" style={{ color: C.faint }}>{data.label}</div>
      <div className="font-mono text-3xl mb-1" style={{ color: tone }}>{data.value}</div>
      <div className="text-xs font-mono mb-3" style={{ color: C.muted }}>{data.sub}</div>
      <p className="text-sm" style={{ color: C.text }}>{data.note}</p>
    </div>
  );
}
