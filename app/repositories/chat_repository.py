from sqlalchemy.orm import Session

from app.db.models import ChatSession, ChatMessage


def get_or_create_session(
    db: Session,
    session_id: str
) -> ChatSession:

    chat_session = db.get(ChatSession, session_id)

    if chat_session is None:
        chat_session = ChatSession(id=session_id)
        db.add(chat_session)
        db.commit()
        db.refresh(chat_session)

    return chat_session


def get_chat_history(
    db: Session,
    session_id: str
) -> list[ChatMessage]:

    return (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at, ChatMessage.id)
        .all()
    )


def save_message(
    db: Session,
    session_id: str,
    role: str,
    content: str
) -> ChatMessage:

    message = ChatMessage(
        session_id=session_id,
        role=role,
        content=content
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    return message