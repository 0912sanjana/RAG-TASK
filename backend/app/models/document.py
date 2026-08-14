from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional

class Document(SQLModel, table=True):
    __tablename__ = "documents"

    id: Optional[int] = Field(default=None, primary_key=True)
    tenant_id: str = Field(index=True)
    user_id: int = Field(index=True)
    filename: str
    file_type: str
    file_size: int
    status: str = Field(default="UPLOADED") # UPLOADED, MASKING_PII, CHUNKING, EMBEDDING, INDEXED, FAILED
    created_at: datetime = Field(default_factory=datetime.utcnow)

class DocumentRead(SQLModel):
    id: int
    filename: str
    file_type: str
    file_size: int
    status: str
    created_at: datetime
