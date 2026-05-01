import { TraceStep } from "./TraceStep";
import type { TraceStep as TraceStepType } from "../types";

interface Props {
  steps: TraceStepType[];
  isStreaming: boolean;
}

export function TracePanel({ steps, isStreaming }: Props) {
  return (
    <div className="flex flex-col h-full">
      <div className="px-4 py-3 border-b border-gray-100">
        <div className="flex items-center gap-2">
          <h2 className="text-sm font-semibold text-gray-700">Agent Trace</h2>
          {isStreaming && (
            <span className="flex items-center gap-1 text-xs text-blue-600">
              <span className="w-1.5 h-1.5 bg-blue-600 rounded-full animate-pulse" />
              thinking...
            </span>
          )}
        </div>
        <p className="text-xs text-gray-400 mt-0.5">Live view of agent tool calls</p>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {steps.length === 0 && !isStreaming ? (
          <p className="text-xs text-gray-400 text-center mt-8">
            Tool calls will appear here when the agent runs.
          </p>
        ) : (
          steps.map((step) => <TraceStep key={step.id} step={step} />)
        )}
      </div>
    </div>
  );
}
