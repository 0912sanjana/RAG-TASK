import pytest
from app.services.pii_service import mask_pii

def test_mask_email():
    text = "Contact john@example.com for information."
    masked = mask_pii(text)
    assert masked == "Contact [EMAIL_REDACTED] for information."

def test_mask_phone():
    text = "Contact number: 9876543210"
    masked = mask_pii(text)
    assert masked == "Contact number: [PHONE_REDACTED]"

def test_mask_password():
    text = "password=SecretPassword123"
    masked = mask_pii(text)
    assert masked == "password=[REDACTED]"

def test_mask_credit_card():
    text = "My card is 4111 1111 1111 1111."
    masked = mask_pii(text)
    assert masked == "My card is [CREDIT_CARD_REDACTED]."

def test_mask_client_id():
    text = "The client is CLIENT-123456"
    masked = mask_pii(text)
    assert masked == "The client is [CLIENT_ID_REDACTED]"

def test_mask_pan():
    text = "PAN is ABCDE1234F."
    masked = mask_pii(text)
    assert masked == "PAN is [PAN_REDACTED]."

def test_mask_aadhaar():
    text = "Aadhaar is 1234 5678 9012."
    masked = mask_pii(text)
    assert masked == "Aadhaar is [AADHAAR_REDACTED]."
