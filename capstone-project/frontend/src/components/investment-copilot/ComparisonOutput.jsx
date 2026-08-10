"use client";

import { C } from "@/lib/investment-copilot/constants";

export default function ComparisonOutput({ data }) {
  if (!data) return null;

  // Determine headers dynamically if present, or infer from rows
  let headers = data.headers;
  if (!headers && data.rows && data.rows.length > 0) {
    const keys = Object.keys(data.rows[0]);
    headers = keys.map((k) => k.toUpperCase());
  }
  if (!headers || headers.length === 0) {
    headers = ["Metric", "NVDA", "AMD", "INTC"];
  }

  // Ensure first header is "Metric"
  const colHeaders = headers[0].toLowerCase() === "metric" ? headers.slice(1) : headers;

  return (
    <div className="rounded-lg border p-4 overflow-x-auto" style={{ borderColor: C.line, background: C.panel }}>
      {data.title && (
        <div className="font-serif text-base mb-3 font-semibold" style={{ color: C.text }}>
          {data.title}
        </div>
      )}
      <table className="w-full text-sm mb-3">
        <thead>
          <tr style={{ color: C.faint }}>
            <th className="text-left font-normal py-1.5 px-2">Metric</th>
            {colHeaders.map((h, i) => (
              <th key={i} className="text-left font-normal py-1.5 px-2 font-mono">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="font-mono">
          {data.rows &&
            data.rows.map((r, i) => {
              const metricName = r.metric || r.label || `Metric ${i + 1}`;
              return (
                <tr key={i} style={{ borderTop: `1px solid ${C.lineSoft}` }}>
                  <td className="py-2 px-2 font-sans" style={{ color: C.muted }}>
                    {metricName}
                  </td>
                  {colHeaders.map((h, j) => {
                    const keyLower = h.toLowerCase();
                    const val = r[keyLower] ?? r[h] ?? r[j] ?? "n/a";
                    return (
                      <td key={j} className="py-2 px-2" style={{ color: C.text }}>
                        {typeof val === "object" ? JSON.stringify(val) : String(val)}
                      </td>
                    );
                  })}
                </tr>
              );
            })}
        </tbody>
      </table>
      {data.note && (
        <p className="text-xs leading-relaxed mt-2" style={{ color: C.muted }}>
          {data.note}
        </p>
      )}
    </div>
  );
}
