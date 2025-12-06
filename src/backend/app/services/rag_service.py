import google.generativeai as genai
import os
import json
import time
from pathlib import Path
from typing import List, Optional

class RAGService:
    def __init__(self, persist_directory: str = "../../data/knowledge_base"):
        """Initialize RAG service using Gemini File API."""
        self.persist_directory = persist_directory
        os.makedirs(persist_directory, exist_ok=True)
        self.index_file = os.path.join(persist_directory, "gemini_files.json")
        
        # Configure Gemini
        if "GOOGLE_API_KEY" not in os.environ:
            print("WARNING: GOOGLE_API_KEY not found in environment variables")
        else:
            genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
            
        self.model = genai.GenerativeModel('gemini-2.5-flash-lite')
        
    def add_document(self, file_path: str, metadata: Optional[dict] = None) -> dict:
        """
        Upload a document to Gemini File API.
        
        Args:
            file_path: Path to the document file
            metadata: Optional metadata
            
        Returns:
            dict with status and document info
        """
        try:
            file_path_obj = Path(file_path)
            
            # Upload to Gemini
            print(f"Uploading {file_path} to Gemini...")
            gemini_file = genai.upload_file(path=file_path, display_name=file_path_obj.name)
            
            # Wait for processing
            while gemini_file.state.name == "PROCESSING":
                print("Waiting for file processing...")
                time.sleep(2)
                gemini_file = genai.get_file(gemini_file.name)
                
            if gemini_file.state.name == "FAILED":
                raise ValueError(f"File processing failed: {gemini_file.state.name}")
                
            print(f"File uploaded successfully: {gemini_file.uri}")
            
            # Store mapping locally
            doc_info = {
                "uri": gemini_file.uri,
                "name": gemini_file.name, # This is the API name (files/...)
                "display_name": gemini_file.display_name,
                "mime_type": gemini_file.mime_type,
                "metadata": metadata or {}
            }
            
            self._save_doc_info(doc_info)
            
            return {
                "status": "success",
                "doc_id": gemini_file.name,
                "filename": file_path_obj.name,
                "chunks": 1 # Conceptually 1 file
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def query(self, query_text: str, k: int = 3) -> str:
        """
        Query the knowledge base by asking Gemini with attached files.
        
        Args:
            query_text: The query string
            k: Ignored for File API (we send all active files or filter)
            
        Returns:
            Relevant context extracted from documents
        """
        try:
            # Get active files from Gemini API (no caching)
            files = self.list_documents()
            
            if not files:
                return "No documentation available in knowledge base."
            
            # Prepare content for generation
            # We will ask Gemini to extract relevant info
            prompt = f"""
            You are a helpful assistant. 
            The user is asking: "{query_text}"
            
            Please check the attached documents and extract the most relevant information, quotes, or troubleshooting steps that answer this question.
            If the documents don't contain the answer, say "No relevant information found in the provided documents."
            
            Output format:
            [Source: Document Name]
            Relevant content...
            """
            
            # Create content list: [prompt, file1, file2, ...]
            # Note: Gemini 1.5 Flash has 1M context, so we can attach many files.
            
            content_parts = [prompt]
            valid_files = []
            
            for doc in files:
                try:
                    # Get the file object from Gemini API
                    g_file = genai.get_file(doc["name"])
                    
                    # Double-check it's still active
                    if g_file.state.name == "ACTIVE":
                        content_parts.append(g_file)
                        valid_files.append(doc["display_name"])
                    else:
                        print(f"Skipping file {doc['name']} - state: {g_file.state.name}")
                except Exception as e:
                    print(f"Error retrieving file {doc['name']}: {e}")
            
            if len(content_parts) == 1:
                return "Error: Could not retrieve any active files from Gemini. Files may have expired."
                
            print(f"Querying with {len(valid_files)} active files: {valid_files}")
            response = self.model.generate_content(content_parts)
            
            return response.text
            
        except Exception as e:
            return f"Error querying knowledge base: {str(e)}"
    
    def list_documents(self) -> List[dict]:
        """List all documents currently available in Gemini File API (no caching)."""
        try:
            # Query Gemini API directly for all files
            files = genai.list_files()
            
            active_docs = []
            for file in files:
                # Only include ACTIVE files (not PROCESSING or FAILED)
                if file.state.name == "ACTIVE":
                    active_docs.append({
                        "uri": file.uri,
                        "name": file.name,
                        "display_name": file.display_name,
                        "mime_type": file.mime_type,
                        "state": file.state.name,
                        "create_time": str(file.create_time) if hasattr(file, 'create_time') else None,
                        "expiration_time": str(file.expiration_time) if hasattr(file, 'expiration_time') else None
                    })
            
            return active_docs
        except Exception as e:
            print(f"Error listing files from Gemini API: {e}")
            return []
        
    def _save_doc_info(self, doc_info: dict):
        """Save document info to local JSON index."""
        docs = self._load_active_files()
        docs.append(doc_info)
        with open(self.index_file, 'w') as f:
            json.dump(docs, f, indent=2)
            
    def _load_active_files(self) -> List[dict]:
        """Load document info from local JSON index."""
        if not os.path.exists(self.index_file):
            return []
        try:
            with open(self.index_file, 'r') as f:
                return json.load(f)
        except:
            return []
