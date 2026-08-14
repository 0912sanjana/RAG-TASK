from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from typing import List
from app.database import get_session
from app.models.audit_log import AuditLog
from app.models.user import User
from app.security.tenant import get_current_user

router = APIRouter(prefix="/api/audit", tags=["audit"])

@router.get("/", response_model=List[AuditLog])
def get_audit_logs(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # Only get logs for the authenticated tenant
    logs = session.exec(
        select(AuditLog)
        .where(AuditLog.tenant_id == current_user.tenant_id)
        .order_by(AuditLog.timestamp.desc())
        .limit(100)
    ).all()
    return logs
