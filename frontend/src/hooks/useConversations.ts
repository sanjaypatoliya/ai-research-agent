import { useState, useCallback, useEffect } from "react";
import type { Conversation, ConversationDetail } from "../types";

const API_URL = import.meta.env.VITE_API_URL ?? "";

export function useConversations() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  const fetchConversations = useCallback(async () => {
    setIsLoading(true);
    try {
      const res = await fetch(`${API_URL}/api/v1/conversations`);
      if (res.ok) {
        const data = await res.json();
        setConversations(data);
      }
    } catch {
      // silently fail
    } finally {
      setIsLoading(false);
    }
  }, []);

  const loadConversation = useCallback(async (id: string): Promise<ConversationDetail | null> => {
    try {
      const res = await fetch(`${API_URL}/api/v1/conversations/${id}`);
      if (res.ok) return await res.json();
    } catch {
      // silently fail
    }
    return null;
  }, []);

  const deleteConversation = useCallback(async (id: string): Promise<boolean> => {
    try {
      const res = await fetch(`${API_URL}/api/v1/conversations/${id}`, { method: "DELETE" });
      if (res.ok || res.status === 204) {
        setConversations((prev) => prev.filter((c) => c.conversation_id !== id));
        return true;
      }
    } catch {
      // silently fail
    }
    return false;
  }, []);

  useEffect(() => {
    fetchConversations();
  }, [fetchConversations]);

  return { conversations, isLoading, fetchConversations, loadConversation, deleteConversation };
}
