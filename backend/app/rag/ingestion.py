import os
import json
import pypdf
from pathlib import Path

class RAGIngestion:
    def __init__(self):
        self.kb_dir = "./knowledge_base"
        os.makedirs(self.kb_dir, exist_ok=True)
        self.index_file = os.path.join(self.kb_dir, "index.json")
        
    def ingest_document(self, file_path: str):
        """Ingest a document into the knowledge base (no embeddings required)."""
        try:
            # Read the document
            text = self._read_file(file_path)
            
            # Generate a unique ID for this document
            doc_id = Path(file_path).stem
            
            # Save the document text
            doc_path = os.path.join(self.kb_dir, f"{doc_id}.txt")
            with open(doc_path, 'w', encoding='utf-8') as f:
                f.write(text)
            
            # Update the index
            index = self._load_index()
            index[doc_id] = {
                "filename": os.path.basename(file_path),
                "size": len(text)
            }
            self._save_index(index)
            
            return {"status": "success", "doc_id": doc_id, "size": len(text)}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def _read_file(self, file_path: str) -> str:
        """Read content from PDF or TXT file."""
        if file_path.endswith('.pdf'):
            reader = pypdf.PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        elif file_path.endswith('.txt'):
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            raise ValueError("Unsupported file type. Only PDF and TXT are supported.")
    
    def _load_index(self) -> dict:
        """Load the document index."""
        if os.path.exists(self.index_file):
            with open(self.index_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_index(self, index: dict):
        """Save the document index."""
        with open(self.index_file, 'w') as f:
            json.dump(index, f, indent=2)
