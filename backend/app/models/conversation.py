from typing import List, Optional
from pydantic import BaseModel


class ConversationSummary(BaseModel):
    conversation_id: str
    title: str
    created_at: str
    updated_at: str


class ConversationMessage(BaseModel):
    role: str
    content: str
    created_at: str


class ConversationDetail(BaseModel):
    conversation_id: str
    title: str
    created_at: str
    updated_at: str
    messages: List[ConversationMessage]
