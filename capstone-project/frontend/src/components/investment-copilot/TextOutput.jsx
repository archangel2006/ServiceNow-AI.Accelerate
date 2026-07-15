"use client";

import { C } from "@/lib/investment-copilot/constants";

export default function TextOutput({ data }) {
  return (
    <div className="rounded-lg border p-4" style={{ borderColor: C.line, background: C.panel }}>
      {data.title && <div className="font-serif text-sm mb-2" style={{ color: C.text }}>{data.title}</div>}
      <p className="text-sm leading-relaxed mb-3" style={{ color: C.text }}>{data.body}</p>
      {data.citations && data.citations.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {data.citations.map((c, i) => (
            <span key={i} className="text-xs px-2.5 py-1 rounded-md border font-mono" style={{ borderColor: C.lineSoft, color: C.muted }}>{c}</span>
          ))}
        </div>
      )}
    </div>
  );
}
