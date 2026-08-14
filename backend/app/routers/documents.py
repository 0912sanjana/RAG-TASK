from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlmodel import Session, select
from typing import List
from app.database import get_session
from app.models.document import Document, DocumentRead
from app.models.user import User
from app.models.audit_log import AuditLog
from app.security.tenant import get_current_user
from app.services.extraction_service import get_loader_for_extension
from app.services.pii_service import mask_pii
from app.services.vector_service import index_document
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/documents", tags=["documents"])

def process_document_background(
    tenant_id: str,
    user_id: int,
    document_id: int,
    filename: str,
    file_bytes: bytes,
    session: Session
):
    try:
        # Fetch document to update status
        doc = session.get(Document, document_id)
        if not doc:
            return
            
        # Extract text
        doc.status = "EXTRACTING"
        session.commit()
        loader = get_loader_for_extension(filename)
        text = loader.extract_text(file_bytes)
        
        # Mask PII
        doc.status = "MASKING_PII"
        session.commit()
        masked_text = mask_pii(text)
        
        # Chunking & Embedding
        doc.status = "EMBEDDING"
        session.commit()
        index_document(
            tenant_id=tenant_id,
            user_id=user_id,
            document_id=document_id,
            document_name=filename,
            text=masked_text
        )
        
        # Indexed
        doc.status = "INDEXED"
        session.commit()
    except Exception as e:
        logger.error(f"Error processing document {document_id}: {e}")
        doc = session.get(Document, document_id)
        if doc:
            doc.status = "FAILED"
            session.commit()

@router.post("/upload", response_model=DocumentRead)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    ext = file.filename.split(".")[-1].lower()
    if ext not in ["pdf", "docx", "txt", "doc"]:
        raise HTTPException(status_code=400, detail="Unsupported file type")
        
    file_bytes = await file.read()
    
    # Create DB entry
    doc = Document(
        tenant_id=current_user.tenant_id,
        user_id=current_user.id,
        filename=file.filename,
        file_type=ext,
        file_size=len(file_bytes),
        status="UPLOADED"
    )
    session.add(doc)
    
    # Log upload
    log = AuditLog(tenant_id=current_user.tenant_id, user_id=current_user.id, action="UPLOAD", resource_id=file.filename, status="SUCCESS")
    session.add(log)
    
    session.commit()
    session.refresh(doc)
    
    # Process in background
    background_tasks.add_task(
        process_document_background,
        tenant_id=current_user.tenant_id,
        user_id=current_user.id,
        document_id=doc.id,
        filename=file.filename,
        file_bytes=file_bytes,
        session=session
    )
    
    return doc

@router.get("/", response_model=List[DocumentRead])
def get_documents(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    docs = session.exec(select(Document).where(Document.tenant_id == current_user.tenant_id)).all()
    return docs
@router.get("/{document_id}", response_model=DocumentRead)
def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    doc = session.get(Document, document_id)
    if not doc or doc.tenant_id != current_user.tenant_id:
        log = AuditLog(tenant_id=current_user.tenant_id, user_id=current_user.id, action="DOCUMENT_ACCESS_DENIED", resource_id=str(document_id), status="FAILED")
        session.add(log)
        session.commit()
        raise HTTPException(status_code=403, detail="Forbidden or document not found")
    return doc

@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    doc = session.get(Document, document_id)
    if not doc or doc.tenant_id != current_user.tenant_id:
        log = AuditLog(tenant_id=current_user.tenant_id, user_id=current_user.id, action="DOCUMENT_ACCESS_DENIED", resource_id=str(document_id), status="FAILED")
        session.add(log)
        session.commit()
        raise HTTPException(status_code=403, detail="Forbidden or document not found")
        
    session.delete(doc)
    log = AuditLog(tenant_id=current_user.tenant_id, user_id=current_user.id, action="DELETE_DOCUMENT", resource_id=str(document_id), status="SUCCESS")
    session.add(log)
    session.commit()
    return {"status": "success", "message": "Document deleted"}
