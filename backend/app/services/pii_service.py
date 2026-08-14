import re

PII_PATTERNS = {
    "EMAIL": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
    "PHONE": r"\b(?:\+?(\d{1,3}))?[-. (]*(\d{3})[-. )]*(\d{3})[-. ]*(\d{4})(?: *x(\d+))?\b",
    "PASSWORD": r"(?i)(password|pwd|secret)\s*[:=]\s*[^\s]+",
    "CLIENT_ID": r"(?i)CLIENT-\d{5,}",
    "AADHAAR": r"\b\d{4}\s\d{4}\s\d{4}\b",
    "PAN": r"\b[A-Z]{5}\d{4}[A-Z]\b",
    "CREDIT_CARD": r"\b(?:\d[ -]*?){13,16}\b"
}

def mask_pii(text: str) -> str:
    masked_text = text
    for pii_type, pattern in PII_PATTERNS.items():
        if pii_type == "PASSWORD":
            # Just replace the value part for password
            masked_text = re.sub(pattern, rf"\1=[REDACTED]", masked_text)
        else:
            masked_text = re.sub(pattern, f"[{pii_type}_REDACTED]", masked_text)
    return masked_text
