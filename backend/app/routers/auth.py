from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from app.database import get_session
from app.models.user import User, UserCreate, UserRead
from app.security.auth import get_password_hash, verify_password, create_access_token
from app.security.tenant import get_current_user
import uuid

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/register", response_model=UserRead)
def register(user_in: UserCreate, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email == user_in.email)).first()
    if user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    tenant_id = f"tenant_{uuid.uuid4().hex[:12]}"
    hashed_password = get_password_hash(user_in.password)
    
    db_user = User(
        name=user_in.name,
        email=user_in.email,
        tenant_id=tenant_id,
        password_hash=hashed_password
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email == form_data.username)).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(
        data={"sub": str(user.id), "tenant_id": user.tenant_id}
    )
    
    # Log successful login
    from app.models.audit_log import AuditLog
    log = AuditLog(tenant_id=user.tenant_id, user_id=user.id, action="LOGIN", status="SUCCESS")
    session.add(log)
    session.commit()
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserRead)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
