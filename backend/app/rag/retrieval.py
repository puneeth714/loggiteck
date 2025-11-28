from app.services.rag_service import RAGService

class RAGRetrieval:
    """Wrapper class for RAG retrieval using ChromaDB and embeddings."""
    
    def __init__(self):
        self.rag_service = RAGService()
        
    def query(self, question: str) -> str:
        """
        Query the knowledge base using semantic search.
        
        Args:
            question: The query string
            
        Returns:
            Relevant context from the knowledge base
        """
        return self.rag_service.query(question, k=3)
