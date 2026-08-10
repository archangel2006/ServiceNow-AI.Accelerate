"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";
import { C } from "@/lib/investment-copilot/constants";
import {
  FileText, TrendingUp, TrendingDown, ShieldAlert, MessageSquare,
} from "@/components/investment-copilot/icons";
import ConfidencePill from "@/components/investment-copilot/ui/ConfidencePill";
import StatusBadge from "@/components/investment-copilot/ui/StatusBadge";

/* ------------------------------------------------------------------ */
/*  MEMO CARD                                                           */
/* ------------------------------------------------------------------ */
export default function MemoCard({ memo, mode, onSubmit }) {
  const [tab, setTab] = useState("summary");
  const tabs = [
    { key: "summary", label: "Summary", icon: FileText },
    { key: "financials", label: "Financials", icon: TrendingUp },
    { key: "comparison", label: "Comparison", icon: TrendingDown },
    { key: "risks", label: "Risks", icon: ShieldAlert },
    { key: "citations", label: "Citations", icon: MessageSquare },
  ];

  return (
    <div className="rounded-lg border overflow-hidden" style={{ borderColor: C.line, background: C.panel }}>
      <div className="px-5 py-4 border-b flex items-start justify-between" style={{ borderColor: C.lineSoft }}>
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="font-serif text-lg" style={{ color: C.text }}>{memo.company}</span>
            <span className="font-mono text-xs" style={{ color: C.faint }}>{memo.ticker}</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-sm" style={{ color: C.teal }}>{memo.thesis}</span>
            <ConfidencePill value={memo.confidence} />
          </div>
        </div>
        <div className="text-right">
          <StatusBadge status={memo.status} decision={memo.decision} />
          <div className="text-xs mt-1" style={{ color: C.faint }}>{memo.author}</div>
        </div>
      </div>

      <div className="flex border-b overflow-x-auto" style={{ borderColor: C.lineSoft }}>
        {tabs.map((t) => (
          <button key={t.key} onClick={() => setTab(t.key)}
            className="flex items-center gap-1.5 px-4 py-2.5 text-sm whitespace-nowrap border-b-2 transition-colors"
            style={{ borderColor: tab === t.key ? C.teal : "transparent", color: tab === t.key ? C.text : C.muted }}>
            <t.icon size={14} /> {t.label}
          </button>
        ))}
      </div>

      <div className="p-5">
        {tab === "summary" && memo.summary ? (
          <ReactMarkdown
            className="text-sm leading-relaxed"
            components={{
              p: ({ node, ...props }) => (
                <p className="text-sm leading-relaxed mb-3" style={{ color: C.text }} {...props} />
              ),
              strong: ({ node, ...props }) => (
                <strong className="font-semibold" style={{ color: C.text }} {...props} />
              ),
              em: ({ node, ...props }) => (
                <em className="italic" style={{ color: C.text }} {...props} />
              ),
              li: ({ node, ...props }) => (
                <li className="ml-4 list-disc text-sm leading-relaxed mb-2" style={{ color: C.text }} {...props} />
              ),
              ul: ({ node, ...props }) => (
                <ul className="mb-3" {...props} />
              ),
              ol: ({ node, ...props }) => (
                <ol className="ml-4 list-decimal mb-3" {...props} />
              ),
              h1: ({ node, ...props }) => (
                <h1 className="text-base font-semibold mt-4 mb-2" style={{ color: C.text }} {...props} />
              ),
              h2: ({ node, ...props }) => (
                <h2 className="text-sm font-semibold mt-4 mb-2" style={{ color: C.text }} {...props} />
              ),
              h3: ({ node, ...props }) => (
                <h3 className="text-sm font-semibold mt-4 mb-2" style={{ color: C.text }} {...props} />
              ),
            }}
          >
            {memo.summary}
          </ReactMarkdown>
        ) : null}
        {tab === "financials" && (
          <div className="grid grid-cols-2 gap-3">
            {memo.financials.map((f, i) => (
              <div key={i} className="rounded-md border px-3 py-2" style={{ borderColor: C.lineSoft }}>
                <div className="text-xs" style={{ color: C.faint }}>{f.label}</div>
                <div className="font-mono text-sm mt-0.5" style={{ color: C.text }}>{f.value}</div>
              </div>
            ))}
          </div>
        )}
        {tab === "comparison" && (
          <table className="w-full text-sm">
            <thead>
              <tr style={{ color: C.faint }}>
                <th className="text-left font-normal py-1">Metric</th>
                <th className="text-left font-normal py-1">NVDA</th>
                <th className="text-left font-normal py-1">AMD</th>
                <th className="text-left font-normal py-1">INTC</th>
              </tr>
            </thead>
            <tbody className="font-mono">
              {memo.comparison.map((r, i) => (
                <tr key={i} style={{ borderTop: `1px solid ${C.lineSoft}` }}>
                  <td className="py-1.5" style={{ color: C.muted, fontFamily: "inherit" }}>{r.metric}</td>
                  <td className="py-1.5" style={{ color: C.text }}>{r.nvda}</td>
                  <td className="py-1.5" style={{ color: C.text }}>{r.amd}</td>
                  <td className="py-1.5" style={{ color: C.text }}>{r.intc}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {tab === "risks" && (
          <ul className="space-y-2">
            {memo.risks.map((r, i) => (
              <li key={i} className="flex items-start gap-2 text-sm" style={{ color: C.text }}>
                <ShieldAlert size={14} className="mt-0.5 flex-shrink-0" style={{ color: C.amber }} />
                {r}
              </li>
            ))}
          </ul>
        )}
        {tab === "citations" && (
          <div className="flex flex-wrap gap-2">
            {memo.citations.map((c, i) => (
              <span key={i} className="text-xs px-2.5 py-1 rounded-md border font-mono" style={{ borderColor: C.lineSoft, color: C.muted }}>{c}</span>
            ))}
          </div>
        )}
      </div>

      {mode === "analyst" && memo.status === "Pending Review" && !memo.submitted && (
        <div className="px-5 pb-4 flex justify-end">
          <button onClick={() => onSubmit(memo.id)} className="px-3 py-1.5 rounded-md text-xs font-medium border transition-colors hover:opacity-90"
            style={{ background: C.successDim, borderColor: C.success, color: C.success }}>
            Submit for manager review
          </button>
        </div>
      )}
      {mode === "analyst" && memo.submitted && (
        <div className="px-5 pb-4 flex justify-end">
          <div className="px-3 py-1.5 rounded-md text-xs font-medium text-center border" style={{ background: C.successDim, color: C.success, borderColor: C.success }}>
            Submitted for manager review
          </div>
        </div>
      )}
    </div>
  );
}
