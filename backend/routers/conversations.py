from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from datetime import datetime
from pathlib import Path
import json
from models.schemas import Conversation, Message

router = APIRouter(prefix="/api")

class AuthData(BaseModel):
    name: str
    email: str
    password: str

class NewConversation(BaseModel):
    title: str
    user_name: str

default_conversations = [
    Conversation(id=1, title="Не могу войти в аккаунт", status="В работе", user_name="Анна", operator_name="Иван", messages=[
        Message(id=1, conversation_id=1, author="Соня", text="Здравствуйте! Не приходит код входа.", created_at="10:24"),
        Message(id=2, conversation_id=1, author="Иван", text="Проверю настройки. Попробуйте запросить код ещё раз.", created_at="10:26"),
    ]),
    Conversation(id=2, title="Вопрос по оплате", status="Новое", user_name="Павел", messages=[]),
]
connections: dict[int, list[WebSocket]] = {}
data_file = Path(__file__).resolve().parent.parent / "data.json"
def save_data():
    data_file.write_text(json.dumps({"users": users, "conversations": [c.model_dump() for c in conversations]}, ensure_ascii=False), encoding="utf-8")
if data_file.exists():
    saved = json.loads(data_file.read_text(encoding="utf-8")); users = saved.get("users", []); conversations = [Conversation.model_validate(c) for c in saved.get("conversations", [])]
else:
    users = [{"name": "Соня", "email": "sonya@example.com", "password": "1234"}]; conversations = default_conversations; save_data()

@router.post("/auth/register")
def register(data: AuthData):
    users.append(data.model_dump())
    save_data()
    return {"name": data.name, "email": data.email, "role": "user"}

@router.post("/auth/login")
def login(data: AuthData):
    user = next((u for u in users if u["email"] == data.email and u["password"] == data.password), None)
    return {"name": user["name"], "email": user["email"], "role": "user"} if user else {"error": "Неверный email или пароль"}

@router.post("/conversations")
def create_conversation(data: NewConversation):
    item = Conversation(id=max([c.id for c in conversations], default=0) + 1, title=data.title, status="Новое", user_name=data.user_name)
    conversations.append(item)
    save_data()
    return item

@router.get("/conversations")
def get_conversations():
    return conversations

@router.get("/conversations/{conversation_id}")
def get_conversation(conversation_id: int):
    return next((c for c in conversations if c.id == conversation_id), None)

async def broadcast(conversation_id: int, payload: dict):
    for ws in connections.get(conversation_id, []):
        await ws.send_json(payload)

@router.websocket("/ws/conversations/{conversation_id}")
async def conversation_socket(websocket: WebSocket, conversation_id: int):
    await websocket.accept()
    connections.setdefault(conversation_id, []).append(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            conversation = next((c for c in conversations if c.id == conversation_id), None)
            if not conversation:
                continue
            if data.get("type") == "message":
                message = Message(id=len(conversation.messages) + 1, conversation_id=conversation_id,
                                  author=data.get("author", "Анна"), text=data.get("text", ""),
                                  file_name=data.get("file_name"), created_at=datetime.now().strftime("%H:%M"))
                conversation.messages.append(message)
                save_data()
                await broadcast(conversation_id, {"type": "message", "message": message.model_dump()})
            if data.get("type") == "status":
                conversation.status = data.get("status", conversation.status)
                save_data()
                await broadcast(conversation_id, {"type": "status", "status": conversation.status})
            if data.get("type") == "read":
                for message in conversation.messages:
                    message.read = True
                await broadcast(conversation_id, {"type": "read"})
    except WebSocketDisconnect:
        connections[conversation_id].remove(websocket)

