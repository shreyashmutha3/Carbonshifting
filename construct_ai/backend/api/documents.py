import os
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session
from ..database.session import get_db
from ..database.models import Document, User
from ..workers.tasks import process_document

router = APIRouter()

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads/")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
def upload_document(
    project_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    # In a real app we'd extract current_user from token via Depends
):
    # Mocking user ID for now
    user_id = 1
    
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        buffer.write(file.file.read())
        
    doc = Document(
        filename=file.filename,
        file_path=file_path,
        project_id=project_id,
        uploaded_by=user_id,
        status="PENDING_PROCESSING"
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    
    # Trigger Celery Task
    process_document.delay(doc.id, file_path)
    
    return {"message": "Document uploaded successfully and sent for processing.", "doc_id": doc.id}

@router.get("/{project_id}")
def get_documents(project_id: int, db: Session = Depends(get_db)):
    docs = db.query(Document).filter(Document.project_id == project_id).all()
    return {"documents": docs}
