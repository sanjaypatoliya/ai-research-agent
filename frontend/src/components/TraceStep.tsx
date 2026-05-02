import type { TraceStep as TraceStepType } from "../types";

interface Props {
  step: TraceStepType;
}

const toolLabel: Record<string, string> = {
  web_search: "Web Search",
  wikipedia_search: "Wikipedia",
  arxiv_search: "arXiv",
};

const toolColor: Record<string, string> = {
  web_search: "bg-blue-50 border-blue-200 text-blue-700",
  wikipedia_search: "bg-purple-50 border-purple-200 text-purple-700",
  arxiv_search: "bg-green-50 border-green-200 text-green-700",
};

export function TraceStep({ step }: Props) {
  const label = toolLabel[step.tool] ?? step.tool;
  const color = toolColor[step.tool] ?? "bg-gray-50 border-gray-200 text-gray-700";
  const isStart = step.step === "tool_start";

  return (
    <div className="flex flex-col gap-1">
      <div className={`flex items-center gap-2 px-3 py-2 rounded-lg border text-xs font-medium ${color}`}>
        <span>{isStart ? "→" : "←"}</span>
        <span>{label}</span>
        <span className="font-normal opacity-70">{isStart ? "searching..." : "done"}</span>
      </div>
      {isStart && step.input && (
        <p className="text-xs text-gray-400 pl-3 truncate">"{step.input}"</p>
      )}
      {!isStart && step.output && (
        <p className="text-xs text-gray-500 pl-3 line-clamp-2">{step.output}</p>
      )}
    </div>
  );
}
