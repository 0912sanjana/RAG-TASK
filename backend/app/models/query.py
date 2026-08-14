from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional

class Query(SQLModel, table=True):
    __tablename__ = "queries"

    id: Optional[int] = Field(default=None, primary_key=True)
    tenant_id: str = Field(index=True)
    user_id: int = Field(index=True)
    session_id: str = Field(default="default", index=True)
    query: str
    answer: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
