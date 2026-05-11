import { useEffect, useRef } from "react";

export type ChatMessage = { id: string; role: "user" | "assistant" | "system"; content: string };

export default function MessageList({ messages, streaming }: { messages: ChatMessage[]; streaming?: string }) {
  const endRef = useRef<HTMLDivElement | null>(null);
  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages.length, streaming]);

  return (
    <div className="flex-1 overflow-y-auto px-6 py-4">
      <div className="mx-auto max-w-3xl space-y-4">
        {messages.map((m) => (
          <div key={m.id} className={m.role === "user" ? "text-right" : "text-left"}>
            <div
              className={`inline-block max-w-[85%] whitespace-pre-wrap rounded-lg px-3 py-2 text-sm ${
                m.role === "user" ? "bg-neutral-900 text-white" : "bg-white border border-neutral-200"
              }`}
            >
              {m.content}
            </div>
          </div>
        ))}
        {streaming !== undefined && (
          <div className="text-left">
            <div className="inline-block max-w-[85%] whitespace-pre-wrap rounded-lg border border-neutral-200 bg-white px-3 py-2 text-sm">
              {streaming}
              <span className="ml-1 inline-block h-3 w-1 animate-pulse bg-neutral-400 align-middle" />
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>
    </div>
  );
}
