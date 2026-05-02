import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { MessageBubble } from "../components/MessageBubble";
import type { Message } from "../types";

describe("MessageBubble", () => {
  it("renders user message content", () => {
    const msg: Message = { id: "1", role: "user", content: "What is LangGraph?" };
    render(<MessageBubble message={msg} />);
    expect(screen.getByText("What is LangGraph?")).toBeInTheDocument();
  });

  it("renders assistant message content", () => {
    const msg: Message = { id: "2", role: "assistant", content: "LangGraph is a framework." };
    render(<MessageBubble message={msg} />);
    expect(screen.getByText("LangGraph is a framework.")).toBeInTheDocument();
  });

  it("shows typing indicator dots when assistant content is empty", () => {
    const msg: Message = { id: "3", role: "assistant", content: "" };
    render(<MessageBubble message={msg} />);
    // Three animated dots are rendered as "·" characters
    const dots = screen.getAllByText("·");
    expect(dots).toHaveLength(3);
  });

  it("does not show typing indicator when user content is empty", () => {
    const msg: Message = { id: "4", role: "user", content: "" };
    render(<MessageBubble message={msg} />);
    expect(screen.queryByText("·")).toBeNull();
  });
});
