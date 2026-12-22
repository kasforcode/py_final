from pydantic import BaseModel
from typing import Optional

class User(BaseModel):
    id: int
    name: str
    role: str = "user"

class Message(BaseModel):
    id: int
    conversation_id: int
    author: str
    text: str
    file_name: Optional[str] = None
    created_at: str
    read: bool = False

class Conversation(BaseModel):
    id: int
    title: str
    status: str
    user_name: str
    operator_name: Optional[str] = None
    participant_count: int = 2
    messages: list[Message] = []
