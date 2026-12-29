from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models import Document


def create_document(
    db: Session,
    document_id: UUID,
    filename: str,
    status: str,
    chunk_count: int
) -> Document:

    document = Document(
        id=str(document_id),
        filename=filename,
        status=status,
        chunk_count=chunk_count
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return document


def get_document(
    db: Session,
    document_id: UUID
) -> Document | None:

    return db.get(Document, str(document_id))
