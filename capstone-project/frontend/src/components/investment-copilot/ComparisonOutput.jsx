"use client";

import { C } from "@/lib/investment-copilot/constants";

export default function ComparisonOutput({ data }) {
  return (
    <div className="rounded-lg border p-4" style={{ borderColor: C.line, background: C.panel }}>
      <div className="font-serif text-sm mb-3" style={{ color: C.text }}>{data.title}</div>
      <table className="w-full text-sm mb-3">
        <thead>
          <tr style={{ color: C.faint }}>
            <th className="text-left font-normal py-1">Metric</th>
            <th className="text-left font-normal py-1">NVDA</th>
            <th className="text-left font-normal py-1">AMD</th>
            <th className="text-left font-normal py-1">INTC</th>
          </tr>
        </thead>
        <tbody className="font-mono">
          {data.rows.map((r, i) => (
            <tr key={i} style={{ borderTop: `1px solid ${C.lineSoft}` }}>
              <td className="py-1.5" style={{ color: C.muted }}>{r.metric}</td>
              <td className="py-1.5" style={{ color: C.text }}>{r.nvda}</td>
              <td className="py-1.5" style={{ color: C.text }}>{r.amd}</td>
              <td className="py-1.5" style={{ color: C.text }}>{r.intc}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="text-sm" style={{ color: C.muted }}>{data.note}</p>
    </div>
  );
}
