import { useChat } from "../hooks/useChat";
import { useConversations } from "../hooks/useConversations";
import { ChatPanel } from "../components/ChatPanel";
import { TracePanel } from "../components/TracePanel";
import { HistorySidebar } from "../components/HistorySidebar";

export function ChatPage() {
  const { messages, traceSteps, isStreaming, conversationId, sendMessage, loadConversation, newConversation } = useChat();
  const { conversations, isLoading, fetchConversations, loadConversation: fetchDetail, deleteConversation } = useConversations();

  const handleSelect = async (id: string) => {
    const detail = await fetchDetail(id);
    if (detail) loadConversation(detail);
  };

  const handleDelete = async (id: string) => {
    await deleteConversation(id);
    if (conversationId === id) newConversation();
  };

  const handleNew = () => {
    newConversation();
  };

  const handleSend = async (text: string) => {
    await sendMessage(text);
    fetchConversations();
  };

  return (
    <div className="h-screen flex flex-col bg-gradient-to-br from-slate-50 to-blue-50">
      {/* Header */}
      <header className="flex items-center justify-between px-6 py-3 bg-white border-b border-gray-100 shadow-sm">
        <div className="flex items-center gap-3">
          <span className="text-xl">🤖</span>
          <div>
            <h1 className="text-base font-bold text-gray-900">AI Research Agent</h1>
            <p className="text-xs text-gray-400">Powered by Claude + LangGraph</p>
          </div>
        </div>
        <div className="flex items-center gap-2 text-xs text-gray-400">
          <span className="w-2 h-2 rounded-full bg-green-400" />
          Web Search · Wikipedia · arXiv
        </div>
      </header>

      {/* Main layout */}
      <div className="flex flex-1 overflow-hidden">
        {/* History Sidebar */}
        <HistorySidebar
          conversations={conversations}
          activeId={conversationId}
          isLoading={isLoading}
          onSelect={handleSelect}
          onDelete={handleDelete}
          onNew={handleNew}
        />

        {/* Chat — 2/3 */}
        <div className="flex-[2] border-r border-gray-100 overflow-hidden">
          <ChatPanel messages={messages} isStreaming={isStreaming} onSend={handleSend} />
        </div>

        {/* Trace — 1/3 */}
        <div className="flex-[1] bg-white overflow-hidden">
          <TracePanel steps={traceSteps} isStreaming={isStreaming} />
        </div>
      </div>
    </div>
  );
}
