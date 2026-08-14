import pytest
from app.security.auth import get_password_hash, verify_password, create_access_token
from datetime import timedelta
from jose import jwt
from app.config import settings

def test_password_hashing():
    password = "SuperSecretPassword123"
    hashed = get_password_hash(password)
    
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword", hashed) is False

def test_jwt_creation_and_expiration():
    data = {"sub": "1", "tenant_id": "tenant_123"}
    # Valid token
    token = create_access_token(data)
    payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
    assert payload.get("sub") == "1"
    assert payload.get("tenant_id") == "tenant_123"
    
    # Expired token
    expired_token = create_access_token(data, expires_delta=timedelta(minutes=-1))
    with pytest.raises(jwt.ExpiredSignatureError):
        jwt.decode(expired_token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
