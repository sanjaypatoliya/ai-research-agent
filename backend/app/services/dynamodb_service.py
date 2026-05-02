import uuid
import boto3
from datetime import datetime, timezone
from typing import List, Optional
from boto3.dynamodb.conditions import Key
from app.config import settings
from app.models.conversation import ConversationSummary, ConversationDetail, ConversationMessage


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _table():
    session = boto3.Session(
        region_name=settings.aws_region,
        profile_name=settings.aws_profile,
    )
    dynamodb = session.resource("dynamodb")
    return dynamodb.Table(settings.dynamodb_table)


def create_conversation(first_message: str) -> str:
    conversation_id = str(uuid.uuid4())
    title = first_message[:60].strip()
    now = _now()
    _table().put_item(Item={
        "pk": conversation_id,
        "sk": "METADATA",
        "entity_type": "CONVERSATION",
        "title": title,
        "created_at": now,
        "updated_at": now,
    })
    return conversation_id


def save_message(conversation_id: str, role: str, content: str) -> None:
    now = _now()
    msg_id = str(uuid.uuid4())
    sk = f"MSG#{now}#{msg_id}"
    table = _table()
    table.put_item(Item={
        "pk": conversation_id,
        "sk": sk,
        "role": role,
        "content": content,
        "created_at": now,
    })
    table.update_item(
        Key={"pk": conversation_id, "sk": "METADATA"},
        UpdateExpression="SET updated_at = :ua",
        ExpressionAttributeValues={":ua": now},
    )


def list_conversations() -> List[ConversationSummary]:
    table = _table()
    response = table.query(
        IndexName="entity-type-index",
        KeyConditionExpression=Key("entity_type").eq("CONVERSATION"),
        ScanIndexForward=False,
    )
    items = response.get("Items", [])
    return [
        ConversationSummary(
            conversation_id=item["pk"],
            title=item["title"],
            created_at=item["created_at"],
            updated_at=item["updated_at"],
        )
        for item in items
    ]


def get_conversation(conversation_id: str) -> Optional[ConversationDetail]:
    table = _table()
    response = table.query(
        KeyConditionExpression=Key("pk").eq(conversation_id),
        ScanIndexForward=True,
    )
    items = response.get("Items", [])
    if not items:
        return None

    metadata = next((i for i in items if i["sk"] == "METADATA"), None)
    if not metadata:
        return None

    messages = [
        ConversationMessage(role=i["role"], content=i["content"], created_at=i["created_at"])
        for i in items if i["sk"].startswith("MSG#")
    ]

    return ConversationDetail(
        conversation_id=conversation_id,
        title=metadata["title"],
        created_at=metadata["created_at"],
        updated_at=metadata["updated_at"],
        messages=messages,
    )


def delete_conversation(conversation_id: str) -> bool:
    table = _table()
    response = table.query(
        KeyConditionExpression=Key("pk").eq(conversation_id),
        ProjectionExpression="pk, sk",
    )
    items = response.get("Items", [])
    if not items:
        return False
    with table.batch_writer() as batch:
        for item in items:
            batch.delete_item(Key={"pk": item["pk"], "sk": item["sk"]})
    return True
