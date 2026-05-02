import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { TracePanel } from "../components/TracePanel";
import type { TraceStep } from "../types";

describe("TracePanel", () => {
  it("shows empty state message when no steps and not streaming", () => {
    render(<TracePanel steps={[]} isStreaming={false} />);
    expect(screen.getByText("Tool calls will appear here when the agent runs.")).toBeInTheDocument();
  });

  it("does not show empty state when streaming with no steps yet", () => {
    render(<TracePanel steps={[]} isStreaming={true} />);
    expect(screen.queryByText("Tool calls will appear here when the agent runs.")).toBeNull();
  });

  it("shows thinking indicator when streaming", () => {
    render(<TracePanel steps={[]} isStreaming={true} />);
    expect(screen.getByText("thinking...")).toBeInTheDocument();
  });

  it("does not show thinking indicator when not streaming", () => {
    render(<TracePanel steps={[]} isStreaming={false} />);
    expect(screen.queryByText("thinking...")).toBeNull();
  });

  it("renders trace steps when provided", () => {
    const steps: TraceStep[] = [
      { id: "1", step: "tool_start", tool: "web_search", input: "LangGraph" },
      { id: "2", step: "tool_end", tool: "web_search", output: "LangGraph is..." },
    ];
    render(<TracePanel steps={steps} isStreaming={false} />);
    expect(screen.getAllByText("Web Search")).toHaveLength(2);
  });

  it("always shows Agent Trace header", () => {
    render(<TracePanel steps={[]} isStreaming={false} />);
    expect(screen.getByText("Agent Trace")).toBeInTheDocument();
    expect(screen.getByText("Live view of agent tool calls")).toBeInTheDocument();
  });
});
