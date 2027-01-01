import { renderHook, act } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { useChat } from "../hooks/useChat";

function makeSSEStream(events: object[]) {
  const text = events.map((e) => `data: ${JSON.stringify(e)}\n\n`).join("");
  const encoded = new TextEncoder().encode(text);
  const stream = new ReadableStream({
    start(controller) {
      controller.enqueue(encoded);
      controller.close();
    },
  });
  return new Response(stream, { headers: { "Content-Type": "text/event-stream" } });
}

describe("useChat", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("starts with empty messages, trace steps, and not streaming", () => {
    const { result } = renderHook(() => useChat());
    expect(result.current.messages).toEqual([]);
    expect(result.current.traceSteps).toEqual([]);
    expect(result.current.isStreaming).toBe(false);
  });

  it("adds user message immediately when sendMessage is called", async () => {
    vi.mocked(fetch).mockResolvedValue(makeSSEStream([{ type: "done" }]));
    const { result } = renderHook(() => useChat());

    await act(async () => {
      await result.current.sendMessage("What is LangGraph?");
    });

    const userMsg = result.current.messages.find((m) => m.role === "user");
    expect(userMsg?.content).toBe("What is LangGraph?");
  });

  it("adds empty assistant placeholder message when sending", async () => {
    vi.mocked(fetch).mockResolvedValue(makeSSEStream([{ type: "done" }]));
    const { result } = renderHook(() => useChat());

    await act(async () => {
      await result.current.sendMessage("Hello");
    });

    const assistantMsg = result.current.messages.find((m) => m.role === "assistant");
    expect(assistantMsg).toBeDefined();
  });

  it("accumulates token events into assistant message content", async () => {
    vi.mocked(fetch).mockResolvedValue(
      makeSSEStream([
        { type: "token", content: "LangGraph " },
        { type: "token", content: "is great." },
        { type: "done" },
      ])
    );
    const { result } = renderHook(() => useChat());

    await act(async () => {
      await result.current.sendMessage("test");
    });

    const assistantMsg = result.current.messages.find((m) => m.role === "assistant");
    expect(assistantMsg?.content).toBe("LangGraph is great.");
  });

  it("adds trace steps from trace events", async () => {
    vi.mocked(fetch).mockResolvedValue(
      makeSSEStream([
        { type: "trace", step: "tool_start", tool: "web_search", input: "LangGraph" },
        { type: "trace", step: "tool_end", tool: "web_search", output: "LangGraph is..." },
        { type: "done" },
      ])
    );
    const { result } = renderHook(() => useChat());

    await act(async () => {
      await result.current.sendMessage("test");
    });

    expect(result.current.traceSteps).toHaveLength(2);
    expect(result.current.traceSteps[0]).toMatchObject({ step: "tool_start", tool: "web_search", input: "LangGraph" });
    expect(result.current.traceSteps[1]).toMatchObject({ step: "tool_end", tool: "web_search", output: "LangGraph is..." });
  });

  it("clears previous trace steps when new message is sent", async () => {
    vi.mocked(fetch).mockResolvedValue(
      makeSSEStream([
        { type: "trace", step: "tool_start", tool: "web_search", input: "first" },
        { type: "done" },
      ])
    );
    const { result } = renderHook(() => useChat());

    await act(async () => {
      await result.current.sendMessage("first question");
    });
    expect(result.current.traceSteps).toHaveLength(1);

    vi.mocked(fetch).mockResolvedValue(makeSSEStream([{ type: "done" }]));
    await act(async () => {
      await result.current.sendMessage("second question");
    });
    expect(result.current.traceSteps).toHaveLength(0);
  });

  it("sets isStreaming to false after done event", async () => {
    vi.mocked(fetch).mockResolvedValue(makeSSEStream([{ type: "done" }]));
    const { result } = renderHook(() => useChat());

    await act(async () => {
      await result.current.sendMessage("test");
    });

    expect(result.current.isStreaming).toBe(false);
  });

  it("shows the message from an error event", async () => {
    vi.mocked(fetch).mockResolvedValue(
      makeSSEStream([{ type: "error", message: "Research took too many steps." }, { type: "done" }])
    );
    const { result } = renderHook(() => useChat());

    await act(async () => {
      await result.current.sendMessage("test");
    });

    const assistantMsg = result.current.messages.find((m) => m.role === "assistant");
    expect(assistantMsg?.content).toBe("Research took too many steps.");
  });

  it("keeps streamed text and adds the error below it", async () => {
    vi.mocked(fetch).mockResolvedValue(
      makeSSEStream([
        { type: "token", content: "Partial report." },
        { type: "error", message: "Research took too many steps." },
        { type: "done" },
      ])
    );
    const { result } = renderHook(() => useChat());

    await act(async () => {
      await result.current.sendMessage("test");
    });

    const assistantMsg = result.current.messages.find((m) => m.role === "assistant");
    expect(assistantMsg?.content).toBe("Partial report.\n\nResearch took too many steps.");
  });

  it("shows error message in assistant bubble on network failure", async () => {
    vi.mocked(fetch).mockRejectedValue(new Error("Network error"));
    const { result } = renderHook(() => useChat());

    await act(async () => {
      await result.current.sendMessage("test");
    });

    const assistantMsg = result.current.messages.find((m) => m.role === "assistant");
    expect(assistantMsg?.content).toBe("Something went wrong. Please try again.");
  });

  it("sets isStreaming to false even after network failure", async () => {
    vi.mocked(fetch).mockRejectedValue(new Error("Network error"));
    const { result } = renderHook(() => useChat());

    await act(async () => {
      await result.current.sendMessage("test");
    });

    expect(result.current.isStreaming).toBe(false);
  });

  it("sends POST request to /api/v1/chat/stream with message body", async () => {
    vi.mocked(fetch).mockResolvedValue(makeSSEStream([{ type: "done" }]));
    const { result } = renderHook(() => useChat());

    await act(async () => {
      await result.current.sendMessage("Hello world");
    });

    expect(fetch).toHaveBeenCalledWith(
      expect.stringContaining("/api/v1/chat/stream"),
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({ message: "Hello world", conversation_id: null }),
      })
    );
  });
});
