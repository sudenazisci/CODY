from pydantic import BaseModel
from typing import List, Optional

class ChatMessage(BaseModel):
    role: str
    content: str

class ManagerChatRequest(BaseModel):
    message: str
    chat_session_id: str
