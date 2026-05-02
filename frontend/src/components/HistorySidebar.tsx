import type { Conversation } from "../types";

interface Props {
  conversations: Conversation[];
  activeId: string | null;
  isLoading: boolean;
  onSelect: (id: string) => void;
  onDelete: (id: string) => void;
  onNew: () => void;
}

function formatDate(iso: string): string {
  const date = new Date(iso);
  const now = new Date();
  const diffDays = Math.floor((now.getTime() - date.getTime()) / 86400000);
  if (diffDays === 0) return "Today";
  if (diffDays === 1) return "Yesterday";
  if (diffDays < 7) return `${diffDays}d ago`;
  return date.toLocaleDateString();
}

export function HistorySidebar({ conversations, activeId, isLoading, onSelect, onDelete, onNew }: Props) {
  return (
    <div className="flex flex-col h-full bg-gray-50 border-r border-gray-200 w-64 shrink-0">
      <div className="px-3 py-3 border-b border-gray-200">
        <button
          onClick={onNew}
          className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-lg bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 transition-colors"
        >
          <span className="text-base leading-none">+</span>
          New Chat
        </button>
      </div>

      <div className="flex-1 overflow-y-auto py-2">
        {isLoading && (
          <p className="text-xs text-gray-400 px-3 py-2">Loading...</p>
        )}
        {!isLoading && conversations.length === 0 && (
          <p className="text-xs text-gray-400 px-3 py-4 text-center">No conversations yet</p>
        )}
        {conversations.map((conv) => (
          <div
            key={conv.conversation_id}
            className={`group flex items-center gap-1 mx-2 mb-1 rounded-lg cursor-pointer transition-colors ${
              activeId === conv.conversation_id
                ? "bg-blue-100 text-blue-900"
                : "hover:bg-gray-100 text-gray-700"
            }`}
          >
            <button
              onClick={() => onSelect(conv.conversation_id)}
              className="flex-1 text-left px-2 py-2 min-w-0"
            >
              <p className="text-xs font-medium truncate">{conv.title}</p>
              <p className="text-xs text-gray-400 mt-0.5">{formatDate(conv.updated_at)}</p>
            </button>
            <button
              onClick={(e) => { e.stopPropagation(); onDelete(conv.conversation_id); }}
              className="opacity-0 group-hover:opacity-100 shrink-0 p-1.5 mr-1 rounded text-gray-400 hover:text-red-500 hover:bg-red-50 transition-all"
              title="Delete"
            >
              <svg className="w-3 h-3" viewBox="0 0 16 16" fill="currentColor">
                <path d="M6.5 1h3a.5.5 0 0 1 .5.5v1H6v-1a.5.5 0 0 1 .5-.5ZM11 2.5v-1A1.5 1.5 0 0 0 9.5 0h-3A1.5 1.5 0 0 0 5 1.5v1H2.506a.58.58 0 0 0-.01 0H1.5a.5.5 0 0 0 0 1h.538l.853 10.66A2 2 0 0 0 4.885 16h6.23a2 2 0 0 0 1.994-1.84l.853-10.66H14.5a.5.5 0 0 0 0-1h-.996a.59.59 0 0 0-.01 0H11Z"/>
              </svg>
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
