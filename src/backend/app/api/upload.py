from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
import shutil
import os
from pathlib import Path
from app.services.rag_service import RAGService

router = APIRouter()

# Directories
LOGS_DIR = Path("../../data/uploads/logs")
DOCS_DIR = Path("../../data/uploads/docs")
LOGS_DIR.mkdir(parents=True, exist_ok=True)
DOCS_DIR.mkdir(parents=True, exist_ok=True)

# Initialize RAG service
rag_service = RAGService()

@router.post("/upload/logs")
async def upload_log(file: UploadFile = File(...)):
    """Upload local incident logs."""
    try:
        file_path = LOGS_DIR / file.filename
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        return {
            "filename": file.filename,
            "status": "uploaded",
            "path": str(file_path),
            "type": "log"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload/docs")
async def upload_doc(file: UploadFile = File(...)):
    """Upload global documentation for RAG."""
    try:
        # Save file
        file_path = DOCS_DIR / file.filename
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Add to RAG vector store
        result = rag_service.add_document(str(file_path), metadata={
            "filename": file.filename,
            "type": "documentation"
        })
        
        if result["status"] == "error":
            raise HTTPException(status_code=500, detail=result["error"])
        
        return {
            "filename": file.filename,
            "status": "uploaded",
            "path": str(file_path),
            "type": "documentation",
            "doc_id": result["doc_id"],
            "chunks": result["chunks"]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/docs/list")
async def list_docs():
    """List all uploaded documentation."""
    try:
        docs = rag_service.list_documents()
        return {"documents": docs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

