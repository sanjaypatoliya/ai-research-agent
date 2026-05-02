import { useState, useRef, useEffect, type KeyboardEvent } from "react";
import { MessageBubble } from "./MessageBubble";
import type { Message } from "../types";

interface Props {
  messages: Message[];
  isStreaming: boolean;
  onSend: (text: string) => void;
}

export function ChatPanel({ messages, isStreaming, onSend }: Props) {
  const [input, setInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = () => {
    const text = input.trim();
    if (!text || isStreaming) return;
    setInput("");
    onSend(text);
  };

  const handleKey = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="flex flex-col h-full">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 ? (
          <div className="min-h-full flex flex-col items-center justify-center text-center px-8">
            <p className="text-3xl mb-3">🔍</p>
            <h2 className="text-lg font-semibold text-gray-800 mb-2">AI Research Agent</h2>
            <p className="text-sm text-gray-400">Ask me anything — I'll search the web and Wikipedia to give you a researched answer.</p>
            <div className="mt-6 space-y-2 w-full max-w-sm">
              {["What is LangGraph and how does it work?", "Latest developments in quantum computing", "Explain RAG in AI systems"].map((s) => (
                <button
                  key={s}
                  onClick={() => onSend(s)}
                  className="w-full text-left text-xs px-4 py-2.5 bg-white border border-gray-200 rounded-xl text-gray-600 hover:bg-blue-50 hover:border-blue-200 hover:text-blue-700 transition-colors"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((m) => <MessageBubble key={m.id} message={m} />)
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="border-t border-gray-100 p-4">
        <div className="flex gap-2 items-end">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKey}
            placeholder="Ask anything... (Enter to send)"
            rows={2}
            className="flex-1 resize-none px-4 py-3 text-sm border border-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
          <button
            onClick={handleSend}
            disabled={!input.trim() || isStreaming}
            className="px-4 py-3 bg-blue-600 text-white rounded-xl text-sm font-medium hover:bg-blue-700 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
          >
            {isStreaming ? "..." : "Send"}
          </button>
        </div>
      </div>
    </div>
  );
}
