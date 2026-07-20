from celery import shared_task
from ..database.session import SessionLocal
from ..database.models import Document
from ..rag.document_pipeline import ingest_document

@shared_task
def process_document(doc_id: int, file_path: str):
    db = SessionLocal()
    try:
        doc = db.query(Document).filter(Document.id == doc_id).first()
        if not doc:
            return "Document not found"
        
        doc.status = "PROCESSING"
        db.commit()
        
        # Run the RAG ingestion pipeline
        success = ingest_document(file_path, str(doc_id))
        
        if success:
            doc.status = "COMPLETED"
        else:
            doc.status = "FAILED"
        db.commit()
        return f"Document {doc_id} processed: {doc.status}"
    except Exception as e:
        db.rollback()
        # Ensure we mark it as failed if something crashes
        doc = db.query(Document).filter(Document.id == doc_id).first()
        if doc:
            doc.status = "FAILED"
            db.commit()
        return str(e)
    finally:
        db.close()
