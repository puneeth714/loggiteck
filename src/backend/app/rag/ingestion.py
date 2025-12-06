from app.services.rag_service import RAGService
import os
import json
import pypdf
from pathlib import Path

class RAGIngestion:
    def __init__(self):
        self.rag_service = RAGService()
        
    def ingest_document(self, file_path: str):
        """Ingest a document into the knowledge base using Google File Grounding."""
        result = self.rag_service.add_document(file_path)
        
        if result.get("status") == "success":
            return result.get("chunks", 1)  # Return number of chunks for compatibility
        else:
            raise Exception(result.get("error", "Unknown error during ingestion"))
