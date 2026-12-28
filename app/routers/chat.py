from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.bot_logic import generate_bot_response
from app.database import get_db
from app.models import ChatSession, Message, User
from app.schemas import ChatTurnResponse, MessageCreate, MessageResponse, SessionResponse
from app.security import get_current_user

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("/session", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    new_session = ChatSession(user_id=current_user.id)
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)
    return new_session

@router.post("/message", response_model=ChatTurnResponse)
async def send_message(
    payload: MessageCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(ChatSession).where(ChatSession.id == payload.session_id))
    chat_session = result.scalar_one_or_none()

    if not chat_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if chat_session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к чужой сессии")

    user_msg = Message(session_id=chat_session.id, sender="user", text=payload.text)
    bot_reply_text = generate_bot_response(payload.text)
    bot_msg = Message(session_id=chat_session.id, sender="bot", text=bot_reply_text)

    db.add_all([user_msg, bot_msg])
    await db.commit()
    await db.refresh(user_msg)
    await db.refresh(bot_msg)

    return ChatTurnResponse(user_message=user_msg, bot_message=bot_msg)

@router.get("/history/{session_id}", response_model=list[MessageResponse])
async def get_history(
    session_id: int = Path(..., gt=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(ChatSession).where(ChatSession.id == session_id))
    chat_session = result.scalar_one_or_none()

    if not chat_session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if chat_session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к чужой сессии")

    msg_result = await db.execute(
        select(Message).where(Message.session_id == session_id).order_by(Message.id.asc())
    )
    return msg_result.scalars().all()
