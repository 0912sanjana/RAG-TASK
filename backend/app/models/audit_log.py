from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional

class AuditLog(SQLModel, table=True):
    __tablename__ = "audit_logs"

    id: Optional[int] = Field(default=None, primary_key=True)
    tenant_id: str = Field(index=True)
    user_id: int = Field(index=True)
    action: str
    resource_id: Optional[str] = None
    status: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
