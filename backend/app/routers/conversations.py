from typing import List
from fastapi import APIRouter, HTTPException
from app.models.conversation import ConversationSummary, ConversationDetail
from app.services import dynamodb_service

router = APIRouter(prefix="/api/v1/conversations", tags=["conversations"])


@router.get("", response_model=List[ConversationSummary])
def list_conversations():
    return dynamodb_service.list_conversations()


@router.get("/{conversation_id}", response_model=ConversationDetail)
def get_conversation(conversation_id: str):
    detail = dynamodb_service.get_conversation(conversation_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return detail


@router.delete("/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: str):
    deleted = dynamodb_service.delete_conversation(conversation_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Conversation not found")
