import fitz  # PyMuPDF
from docx import Document as DocxDocument
from typing import Protocol
from abc import ABC, abstractmethod
import io

class DocumentLoader(ABC):
    @abstractmethod
    def extract_text(self, file_bytes: bytes) -> str:
        pass

class PDFLoader(DocumentLoader):
    def extract_text(self, file_bytes: bytes) -> str:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text() + "\n"
        return text

class DOCXLoader(DocumentLoader):
    def extract_text(self, file_bytes: bytes) -> str:
        doc = DocxDocument(io.BytesIO(file_bytes))
        return "\n".join([para.text for para in doc.paragraphs])

class TXTLoader(DocumentLoader):
    def extract_text(self, file_bytes: bytes) -> str:
        return file_bytes.decode("utf-8", errors="ignore")

def get_loader_for_extension(filename: str) -> DocumentLoader:
    ext = filename.split(".")[-1].lower()
    if ext == "pdf":
        return PDFLoader()
    elif ext in ["docx", "doc"]:
        return DOCXLoader()
    elif ext == "txt":
        return TXTLoader()
    else:
        raise ValueError(f"Unsupported file type: {ext}")
