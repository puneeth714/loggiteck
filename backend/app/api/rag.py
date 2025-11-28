from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from app.rag.ingestion import RAGIngestion
from app.rag.retrieval import RAGRetrieval
import shutil
from pathlib import Path

router = APIRouter()

UPLOAD_DIR = Path("uploads/docs")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str

@router.post("/ingest")
async def ingest_document(file: UploadFile = File(...)):
    try:
        file_path = UPLOAD_DIR / file.filename
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        ingestion = RAGIngestion()
        num_chunks = ingestion.ingest_document(str(file_path))
        
        return {"filename": file.filename, "status": "ingested", "chunks": num_chunks}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/query", response_model=QueryResponse)
async def query_knowledge_base(request: QueryRequest):
    try:
        retrieval = RAGRetrieval()
        answer = retrieval.query(request.query)
        return QueryResponse(answer=answer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
