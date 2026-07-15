"use client";

import { useState, useRef, useEffect } from "react";
import { C } from "@/lib/investment-copilot/constants";
import { Send } from "@/components/investment-copilot/icons";
import TraceList from "@/components/investment-copilot/ui/TraceList";
import ChipRow from "@/components/investment-copilot/ui/ChipRow";
import InlineFollowUps from "@/components/investment-copilot/ui/InlineFollowUps";
import MemoCard from "@/components/investment-copilot/MemoCard";
import ComparisonOutput from "@/components/investment-copilot/ComparisonOutput";
import MetricOutput from "@/components/investment-copilot/MetricOutput";
import TextOutput from "@/components/investment-copilot/TextOutput";

/* ------------------------------------------------------------------ */
/*  CHAT PANEL (shared scaffolding)                                     */
/* ------------------------------------------------------------------ */
export default function ChatPanel({
  stickyHeader,
  topContent,
  topFollowUps,
  topFollowUpsLabel,
  messages,
  onInlineChipClick,
  dummyQs,
  dummyLabel,
  onDummyClick,
  onAsk,
  placeholder,
  view = "analyst",
}) {
  const [input, setInput] = useState("");
  const scrollRef = useRef(null);
  const chatFontSize = "13px";
  const chatCss = `
    .ic-chat * { font-size: ${chatFontSize} !important; }
    .ic-chat .font-serif { font-size: ${chatFontSize} !important; }
    .ic-chat .font-mono { font-size: ${chatFontSize} !important; }
    .ic-chat .font-medium { font-size: ${chatFontSize} !important; }
    .ic-chat .text-3xl { font-size: calc(${chatFontSize} * 2.2) !important; }
  `;

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  return (
    <div className="flex-1 flex flex-col min-h-0 ic-chat" style={{ fontSize: chatFontSize }}>
      <style>{chatCss}</style>
      {stickyHeader}
      <div ref={scrollRef} className="flex-1 overflow-y-auto px-6 py-6 space-y-5" style={{ background: C.paper }}>
        {topContent}
        {messages.length === 0 && topFollowUps && topFollowUps.length > 0 && (
          <div className="max-w-2xl mx-auto">
            <InlineFollowUps items={topFollowUps} onClick={onInlineChipClick} label={topFollowUpsLabel} />
          </div>
        )}
        {messages.map((m) =>
          m.role === "user" ? (
            <div key={m.id} className="flex justify-end">
              <div className="max-w-lg px-4 py-2.5 rounded-md text-sm" style={{ background: C.ink, color: "#FAF9F5" }}>{m.text}</div>
            </div>
          ) : (
            <div key={m.id} className="max-w-2xl">
              <TraceList steps={m.steps} activeIndex={m.activeIndex} done={m.done} />
              {m.done && m.output && (
                <>
                  {m.output.type === "memo" && <MemoCard memo={m.output.data} mode="chat" />}
                  {m.output.type === "comparison" && <ComparisonOutput data={m.output.data} />}
                  {m.output.type === "metric" && <MetricOutput data={m.output.data} />}
                  {m.output.type === "text" && <TextOutput data={m.output.data} />}
                  {/* Suggested follow-ups/actions live right under this specific
                      response, not pinned to the footer. For manager view we
                      filter submit CTAs and only surface approval/rejection
                      recommendations when the memo's confidence crosses a
                      threshold. */}
                  {(() => {
                    let followUps = m.followUps ? [...m.followUps] : [];
                    if (view === "manager") {
                      followUps = followUps.filter((it) => it.action !== "submit");
                      if (m.output && m.output.type === "memo" && m.output.data) {
                        const conf = m.output.data.confidence || 0;
                        if (conf >= 75) {
                          followUps.push({ label: "Agent recommends: Approve this memo", action: "decision_recommendation", decision: "Approved" });
                        } else if (conf <= 40) {
                          followUps.push({ label: "Agent recommends: Reject this memo", action: "decision_recommendation", decision: "Rejected" });
                        }
                      }
                    }
                    return <InlineFollowUps items={followUps} onClick={onInlineChipClick} label={followUps && followUps.length ? "Follow up on this" : null} />;
                  })()}
                </>
              )}
            </div>
          )
        )}
      </div>
      <div className="px-6 pt-1 pb-3 flex-shrink-0" style={{ background: C.paper }}>
        <ChipRow items={dummyQs} onClick={onDummyClick} label={dummyLabel} />
        <div className="flex items-center gap-2 px-3 py-2 rounded-md border" style={{ borderColor: C.line, background: C.panel }}>
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && input.trim()) { onAsk(input.trim()); setInput(""); }
            }}
            placeholder={placeholder}
            className="flex-1 bg-transparent outline-none text-sm"
            style={{ color: C.text }}
          />
          <button
            onClick={() => { if (input.trim()) { onAsk(input.trim()); setInput(""); } }}
            className="flex-shrink-0 flex items-center justify-center rounded-md w-8 h-8 transition-colors"
            style={{ background: C.ink, color: "#FAF9F5" }}
          >
            <Send size={14} />
          </button>
        </div>
      </div>
    </div>
  );
}
