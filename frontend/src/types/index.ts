export type MessageRole = "user" | "assistant";

export interface Message {
  id: string;
  role: MessageRole;
  content: string;
}

export type TraceStepType = "tool_start" | "tool_end";

export interface TraceStep {
  id: string;
  step: TraceStepType;
  tool: string;
  input?: string;
  output?: string;
}
