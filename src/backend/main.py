from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import upload, analysis, rag, agent
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="LoggiTeck API", description="Backend for LoggiTeck Agentic AI Platform")

# CORS configuration
origins = [
    "http://localhost:5173",  # Vite default port
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, tags=["Upload"])
app.include_router(analysis.router, prefix="/api", tags=["Analysis"])
app.include_router(rag.router, prefix="/api/rag", tags=["RAG"])
app.include_router(agent.router, prefix="/api", tags=["Agent"])

@app.get("/")
async def root():
    return {"message": "Welcome to LoggiTeck API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
