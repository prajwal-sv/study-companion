"use client";

import { useQuery } from "@tanstack/react-query";
import { useEffect, useRef, useState } from "react";
import { api, BASE, getToken } from "@/shared/api/client";

type Doc = { id: number; filename: string };
type Citation = { document_id: number; page: number };

export default function ChatPage() {
  const [question, setQuestion] = useState("");
  const [asked, setAsked] = useState("");
  const [answer, setAnswer] = useState("");
  const [citations, setCitations] = useState<Citation[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);
  // Which source card is open in the viewer
  const [selected, setSelected] = useState<Citation | null>(null);
  // The documents list (same cache as the Library page), used to show file names
  const { data: docs } = useQuery<Doc[]>({
    queryKey: ["documents"],
    queryFn: () => api("/api/library/documents"),
  });
  const nameOf = (id: number) => docs?.find((d) => d.id === id)?.filename ?? `Document ${id}`;
  const { data: pageData, isLoading: pageLoading } = useQuery<{ filename: string; page: number; text: string }>({
    queryKey: ["page", selected?.document_id, selected?.page],
    queryFn: () => api(`/api/library/page?document_id=${selected!.document_id}&page=${selected!.page}`),
    enabled: selected !== null,
  });

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "auto", block: "end" });
  }, [answer, asked, error]);

  // Send the question and read the answer piece by piece
  async function ask() {
    if (!question.trim() || loading) return;
    setAsked(question);
    setAnswer("");
    setCitations([]);
    setError("");
    setSelected(null);
    setLoading(true);
    try {
      const res = await fetch(BASE + "/api/chat/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${getToken()}` },
        body: JSON.stringify({ question }),
      });
      if (!res.ok || !res.body) throw new Error(`Request failed (${res.status})`);

      // Each SSE message looks like "data: {...}" followed by a blank line
      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const messages = buffer.split("\n\n");
        buffer = messages.pop() ?? "";
        for (const m of messages) {
          const data = JSON.parse(m.replace("data: ", ""));
          if (data.token !== undefined) setAnswer((a) => a + data.token);
          if (data.citations) setCitations(data.citations);
        }
      }
    } catch (e) {
      setError((e as Error).message);
    }
    setLoading(false);
  }

  return (
    <div className="chat-layout">
      <section aria-label="Conversation" className="chat-conversation">
        <h1 className="chat-title bg-gradient-to-r from-indigo-400 to-fuchsia-400 bg-clip-text text-3xl font-bold text-transparent">
          Chat
        </h1>

        <div className="chat-messages space-y-4">
          {/* Empty state before the first question */}
          {!asked && <p className="mt-20 text-center text-slate-400">Ask anything about your notes.</p>}

          {asked && (
            <div className="fade-up ml-auto w-fit max-w-[80%] rounded-2xl bg-gradient-to-r from-indigo-500 to-fuchsia-500 px-5 py-3">
              {asked}
            </div>
          )}

          {/* The streaming answer; the blinking bar shows it is still typing */}
          {(answer || loading) && (
            <div className="fade-up max-w-[85%] whitespace-pre-wrap rounded-2xl border border-white/10 bg-white/5 px-5 py-3">
              {answer}
              {loading && <span className="animate-pulse">▍</span>}
            </div>
          )}
          {error && <p className="text-sm text-red-400">{error}</p>}
          <div aria-hidden="true" ref={messagesEndRef} />
        </div>

        <div className="chat-composer">
          <input
            aria-label="Ask a question about your notes"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && ask()}
            placeholder="Ask a question..."
            className="chat-input rounded-lg border border-white/10 bg-white/5 px-4 py-3 outline-none transition focus:border-indigo-400 focus:shadow-[0_0_20px_rgba(99,102,241,0.5)]"
          />
          <button
            onClick={ask}
            disabled={loading}
            className="rounded-lg bg-gradient-to-r from-indigo-500 to-fuchsia-500 px-6 font-semibold transition hover:scale-105 hover:shadow-[0_0_30px_rgba(217,70,239,0.6)] disabled:opacity-50"
            type="button"
          >
            Ask
          </button>
        </div>
      </section>

      <aside aria-label="Sources" className="chat-sources space-y-3 overflow-y-auto rounded-2xl border border-white/10 bg-white/5 p-5">
        <h2 className="font-semibold text-indigo-300">Sources</h2>
        {citations.length === 0 && <p className="text-sm text-slate-400">Sources appear here after an answer.</p>}
        {citations.map((c, i) => (
          <button
            key={i}
            onClick={() => setSelected(c)}
            style={{ animationDelay: `${i * 100}ms` }}
            className={`fade-up w-full rounded-lg border px-4 py-3 text-left text-sm transition hover:scale-[1.02] hover:shadow-[0_0_20px_rgba(99,102,241,0.4)] ${
              selected?.document_id === c.document_id && selected?.page === c.page
                ? "border-fuchsia-400 bg-fuchsia-500/10"
                : "border-indigo-500/30 bg-indigo-500/10"
            }`}
          >
            <p className="font-medium">{nameOf(c.document_id)}</p>
            <p className="text-slate-400">Page {c.page}</p>
          </button>
        ))}

        {/* The source viewer: the text of the clicked page */}
        {selected && (
          <div className="fade-up rounded-lg border border-fuchsia-400/40 bg-black/20 p-4 shadow-[0_0_30px_rgba(217,70,239,0.25)]">
            {pageLoading && <div className="h-24 animate-pulse rounded bg-white/10" />}
            {pageData && (
              <>
                <p className="mb-2 text-xs text-fuchsia-300">
                  {pageData.filename}, page {pageData.page}
                </p>
                <p className="whitespace-pre-wrap text-sm text-slate-300">{pageData.text}</p>
              </>
            )}
          </div>
        )}
      </aside>
    </div>
  );
}