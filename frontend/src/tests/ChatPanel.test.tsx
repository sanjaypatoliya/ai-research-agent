import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { ChatPanel } from "../components/ChatPanel";
import type { Message } from "../types";

const onSend = vi.fn();

describe("ChatPanel", () => {
  beforeEach(() => {
    onSend.mockClear();
  });

  it("shows empty state with suggestion prompts when no messages", () => {
    render(<ChatPanel messages={[]} isStreaming={false} onSend={onSend} />);
    expect(screen.getByText("AI Research Agent")).toBeInTheDocument();
    expect(screen.getByText("What is LangGraph and how does it work?")).toBeInTheDocument();
    expect(screen.getByText("Latest developments in quantum computing")).toBeInTheDocument();
    expect(screen.getByText("Explain RAG in AI systems")).toBeInTheDocument();
  });

  it("calls onSend with prompt text when suggestion is clicked", async () => {
    render(<ChatPanel messages={[]} isStreaming={false} onSend={onSend} />);
    await userEvent.click(screen.getByText("What is LangGraph and how does it work?"));
    expect(onSend).toHaveBeenCalledWith("What is LangGraph and how does it work?");
  });

  it("renders user and assistant messages when provided", () => {
    const messages: Message[] = [
      { id: "1", role: "user", content: "Hello" },
      { id: "2", role: "assistant", content: "Hi there!" },
    ];
    render(<ChatPanel messages={messages} isStreaming={false} onSend={onSend} />);
    expect(screen.getByText("Hello")).toBeInTheDocument();
    expect(screen.getByText("Hi there!")).toBeInTheDocument();
  });

  it("hides suggestion prompts when messages are present", () => {
    const messages: Message[] = [{ id: "1", role: "user", content: "Hello" }];
    render(<ChatPanel messages={messages} isStreaming={false} onSend={onSend} />);
    expect(screen.queryByText("What is LangGraph and how does it work?")).toBeNull();
  });

  it("send button is disabled when input is empty", () => {
    render(<ChatPanel messages={[]} isStreaming={false} onSend={onSend} />);
    expect(screen.getByRole("button", { name: /send/i })).toBeDisabled();
  });

  it("send button is enabled when input has text", async () => {
    render(<ChatPanel messages={[]} isStreaming={false} onSend={onSend} />);
    await userEvent.type(screen.getByPlaceholderText(/ask anything/i), "Hello");
    expect(screen.getByRole("button", { name: /send/i })).toBeEnabled();
  });

  it("send button is disabled when streaming even with text", async () => {
    render(<ChatPanel messages={[]} isStreaming={true} onSend={onSend} />);
    await userEvent.type(screen.getByPlaceholderText(/ask anything/i), "Hello");
    expect(screen.getByRole("button", { name: "..." })).toBeDisabled();
  });

  it("calls onSend and clears input when send button clicked", async () => {
    render(<ChatPanel messages={[]} isStreaming={false} onSend={onSend} />);
    const textarea = screen.getByPlaceholderText(/ask anything/i) as HTMLTextAreaElement;
    await userEvent.type(textarea, "Hello");
    await userEvent.click(screen.getByRole("button", { name: /send/i }));
    expect(onSend).toHaveBeenCalledWith("Hello");
    expect(textarea.value).toBe("");
  });

  it("calls onSend when Enter is pressed", async () => {
    render(<ChatPanel messages={[]} isStreaming={false} onSend={onSend} />);
    await userEvent.type(screen.getByPlaceholderText(/ask anything/i), "Hello{Enter}");
    expect(onSend).toHaveBeenCalledWith("Hello");
  });

  it("does not call onSend when Shift+Enter is pressed", async () => {
    render(<ChatPanel messages={[]} isStreaming={false} onSend={onSend} />);
    await userEvent.type(screen.getByPlaceholderText(/ask anything/i), "Hello{Shift>}{Enter}{/Shift}");
    expect(onSend).not.toHaveBeenCalled();
  });

  it("does not call onSend when input is only whitespace", async () => {
    render(<ChatPanel messages={[]} isStreaming={false} onSend={onSend} />);
    await userEvent.type(screen.getByPlaceholderText(/ask anything/i), "   {Enter}");
    expect(onSend).not.toHaveBeenCalled();
  });

  it("shows ... in button while streaming", () => {
    render(<ChatPanel messages={[]} isStreaming={true} onSend={onSend} />);
    expect(screen.getByRole("button", { name: "..." })).toBeInTheDocument();
  });
});
