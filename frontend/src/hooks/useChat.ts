import { useState, useCallback } from "react";
import type { Message, TraceStep } from "../types";

const API_URL = import.meta.env.VITE_API_URL ?? "";

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [traceSteps, setTraceSteps] = useState<TraceStep[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);

  const sendMessage = useCallback(async (text: string) => {
    const userMsg: Message = { id: crypto.randomUUID(), role: "user", content: text };
    setMessages((prev) => [...prev, userMsg]);
    setTraceSteps([]);

    const assistantId = crypto.randomUUID();
    setMessages((prev) => [...prev, { id: assistantId, role: "assistant", content: "" }]);
    setIsStreaming(true);

    try {
      const res = await fetch(`${API_URL}/api/v1/chat/stream`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text }),
      });

      const reader = res.body!.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });

        const lines = buffer.split("\n");
        buffer = lines.pop() ?? "";

        for (const line of lines) {
          if (!line.startsWith("data: ")) continue;
          const raw = line.slice(6).trim();
          if (!raw) continue;

          try {
            const event = JSON.parse(raw);

            if (event.type === "token") {
              setMessages((prev) =>
                prev.map((m) =>
                  m.id === assistantId ? { ...m, content: m.content + event.content } : m
                )
              );
            } else if (event.type === "trace") {
              setTraceSteps((prev) => [
                ...prev,
                { id: crypto.randomUUID(), step: event.step, tool: event.tool, input: event.input, output: event.output },
              ]);
            } else if (event.type === "done" || event.type === "error") {
              break;
            }
          } catch {
            // skip malformed events
          }
        }
      }
    } catch (e) {
      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantId ? { ...m, content: "Something went wrong. Please try again." } : m
        )
      );
    } finally {
      setIsStreaming(false);
    }
  }, []);

  return { messages, traceSteps, isStreaming, sendMessage };
}
