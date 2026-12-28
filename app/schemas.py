from datetime import datetime
from pydantic import BaseModel, Field, field_validator

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=4, max_length=100)

    @field_validator("username", "password")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Поле не может состоять только из пробелов")
        return v

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class SessionResponse(BaseModel):
    id: int
    user_id: int
    created_at: datetime

    model_config = {"from_attributes": True}

class MessageCreate(BaseModel):
    session_id: int = Field(..., gt=0)
    text: str = Field(..., min_length=1, max_length=2000)

    @field_validator("text")
    @classmethod
    def text_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Сообщение не может быть пустым")
        return v.strip()

class MessageResponse(BaseModel):
    id: int
    sender: str
    text: str
    created_at: datetime

    model_config = {"from_attributes": True}

class ChatTurnResponse(BaseModel):
    user_message: MessageResponse
    bot_message: MessageResponse
