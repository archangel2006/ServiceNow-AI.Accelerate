"use client";

import { useState, useRef, useEffect } from "react";
import { C } from "@/lib/investment-copilot/constants";
import { Send } from "@/components/investment-copilot/icons";
import CollapsibleTrace from "@/components/investment-copilot/ui/CollapsibleTrace";
import MemoCard from "@/components/investment-copilot/MemoCard";
import ComparisonOutput from "@/components/investment-copilot/ComparisonOutput";
import MetricOutput from "@/components/investment-copilot/MetricOutput";
import TextOutput from "@/components/investment-copilot/TextOutput";

/* ------------------------------------------------------------------ */
/*  CHAT PANEL                                                          */
/* ------------------------------------------------------------------ */
export default function ChatPanel({
  stickyHeader,
  topContent,
  messages,
  onAsk,
  placeholder,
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

  function submit() {
    if (input.trim()) { onAsk(input.trim()); setInput(""); }
  }

  return (
    <div className="flex-1 flex flex-col min-h-0 ic-chat" style={{ fontSize: chatFontSize }}>
      <style>{chatCss}</style>
      {stickyHeader}
      <div ref={scrollRef} className="flex-1 overflow-y-auto px-6 py-6 space-y-5" style={{ background: C.paper }}>
        {topContent}

        {messages.map((m) =>
          m.role === "user" ? (
            <div key={m.id} className="flex justify-end">
              <div
                className="max-w-lg px-4 py-2.5 rounded-md text-sm"
                style={{ background: C.ink, color: "#FAF9F5" }}
              >
                {m.text}
              </div>
            </div>
          ) : (
            <div key={m.id} className="max-w-2xl">
              {/* Collapsible trace — shows loading indicator while waiting,
                  collapsed by default once response arrives */}
              <CollapsibleTrace steps={m.traceSteps} isLoading={m.loading} />

              {/* Error state — clean user-facing message only */}
              {m.error && !m.loading && (
                <div
                  className="rounded-md border px-4 py-3 text-sm"
                  style={{ borderColor: C.danger, background: C.dangerDim, color: C.danger }}
                >
                  {m.error}
                </div>
              )}

              {/* Response output — rendered only once done */}
              {!m.loading && !m.error && m.output && (
                <>
                  {m.output.type === "memo" && <MemoCard memo={m.output.data} mode="chat" />}
                  {m.output.type === "comparison" && <ComparisonOutput data={m.output.data} />}
                  {m.output.type === "metric" && <MetricOutput data={m.output.data} />}
                  {m.output.type === "text" && <TextOutput data={m.output.data} />}
                </>
              )}
            </div>
          )
        )}
      </div>

      {/* Input bar */}
      <div className="px-6 pt-1 pb-3 flex-shrink-0" style={{ background: C.paper }}>
        <div
          className="flex items-center gap-2 px-3 py-2 rounded-md border"
          style={{ borderColor: C.line, background: C.panel }}
        >
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => { if (e.key === "Enter") submit(); }}
            placeholder={placeholder}
            className="flex-1 bg-transparent outline-none text-sm"
            style={{ color: C.text }}
          />
          <button
            onClick={submit}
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
