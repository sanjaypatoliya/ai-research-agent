import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { TraceStep } from "../components/TraceStep";
import type { TraceStep as TraceStepType } from "../types";

describe("TraceStep", () => {
  it("renders web search tool start with arrow and label", () => {
    const step: TraceStepType = { id: "1", step: "tool_start", tool: "web_search", input: "LangGraph" };
    render(<TraceStep step={step} />);
    expect(screen.getByText("Web Search")).toBeInTheDocument();
    expect(screen.getByText("→")).toBeInTheDocument();
    expect(screen.getByText("searching...")).toBeInTheDocument();
  });

  it("renders web search tool end with reverse arrow", () => {
    const step: TraceStepType = { id: "2", step: "tool_end", tool: "web_search", output: "LangGraph is a framework" };
    render(<TraceStep step={step} />);
    expect(screen.getByText("←")).toBeInTheDocument();
    expect(screen.getByText("done")).toBeInTheDocument();
  });

  it("shows input query on tool_start", () => {
    const step: TraceStepType = { id: "3", step: "tool_start", tool: "web_search", input: "quantum computing" };
    render(<TraceStep step={step} />);
    expect(screen.getByText(/"quantum computing"/)).toBeInTheDocument();
  });

  it("shows output on tool_end", () => {
    const step: TraceStepType = { id: "4", step: "tool_end", tool: "wikipedia_search", output: "Quantum computing uses qubits." };
    render(<TraceStep step={step} />);
    expect(screen.getByText("Quantum computing uses qubits.")).toBeInTheDocument();
  });

  it("renders Wikipedia tool with correct label", () => {
    const step: TraceStepType = { id: "5", step: "tool_start", tool: "wikipedia_search", input: "Python" };
    render(<TraceStep step={step} />);
    expect(screen.getByText("Wikipedia")).toBeInTheDocument();
  });

  it("renders unknown tool name as-is", () => {
    const step: TraceStepType = { id: "6", step: "tool_start", tool: "custom_tool", input: "test" };
    render(<TraceStep step={step} />);
    expect(screen.getByText("custom_tool")).toBeInTheDocument();
  });

  it("does not show input section on tool_end", () => {
    const step: TraceStepType = { id: "7", step: "tool_end", tool: "web_search", output: "some result" };
    render(<TraceStep step={step} />);
    expect(screen.queryByText(/searching.../)).toBeNull();
  });
});
