# LoggiTeck - Getting Started

## Prerequisites
- Python 3.9+
- Node.js 18+
- Google Gemini API Key

## Setup

### Backend Setup

1. Navigate to the backend directory:
```bash
cd src/backend
```

2. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file from the example:
```bash
cp .env.example .env
```

5. Add your Google API key to `.env`:
```
GOOGLE_API_KEY=your_actual_api_key_here
```

6. Run the backend server:
```bash
uvicorn main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd src/frontend
```

2. Install dependencies (if not already done):
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

## Cluster Context Gathering

To provide better incident investigation, you can gather comprehensive cluster context:

```bash
# Gather complete cluster context
python3 scripts/gather_cluster_context.py -o data/knowledge_base/cluster_context.json

# Gather namespace-specific context
python3 scripts/gather_cluster_context.py -n <namespace> -o context.json

# Generate human-readable report
python3 scripts/gather_cluster_context.py -o cluster_report.txt -f text
```

**What it collects:**
- Node status and resources
- Pod statuses and restart counts
- Services and endpoints
- Deployments and StatefulSets
- Recent cluster events
- Resource quotas and network policies

Upload the generated JSON file to the "Global Docs" section to enhance the AI's understanding of your cluster.

See [docs/cluster_context_script.md](docs/cluster_context_script.md) for detailed documentation.

## Usage

### Agentic Investigation Workflow
1. Start a new investigation with an incident description
2. Optionally upload log files during initialization
3. The triage agent will analyze your description and request logs if needed
4. Upload requested logs
5. Trigger analysis to run platform, app, correlation, and RCA agents
6. View the comprehensive RCA report

### Global Knowledge Base
1. Navigate to the "Global Docs" section
2. Upload documentation (PDF, TXT files) for troubleshooting guides
3. The RAG system will use this knowledge base during investigations
4. Query the knowledge base directly via the chat interface

## API Endpoints

- `GET /` - Welcome message
- `GET /health` - Health check
- `POST /api/start` - Start investigation with incident description and optional logs
- `POST /api/{session_id}/upload` - Upload additional logs for an investigation
- `POST /api/{session_id}/analyze` - Trigger the analysis workflow
- `POST /api/{session_id}/chat` - Chat with the agent
- `POST /api/rag/ingest` - Upload documentation to knowledge base
- `POST /api/rag/query` - Query the knowledge base

## Project Structure

```
loggiteck/
├── src/                      # Source code
│   ├── backend/              # FastAPI backend
│   │   ├── app/
│   │   │   ├── agents/       # AI agents (triage, platform, app, correlation)
│   │   │   ├── api/          # API endpoints
│   │   │   ├── graph/        # LangGraph workflow
│   │   │   ├── rag/          # RAG ingestion & retrieval
│   │   │   └── services/     # RAG service using Gemini File API
│   │   ├── main.py           # FastAPI entry point
│   │   └── requirements.txt
│   └── frontend/             # React + TypeScript frontend
│       ├── src/
│       │   ├── components/   # UI components
│       │   ├── services/     # API client
│       │   └── App.tsx
│       └── package.json
├── docs/                     # Documentation
│   ├── design_details.md
│   ├── product_doc.md
│   └── frontend_README.md
├── data/                     # Data files (gitignored)
│   ├── knowledge_base/       # RAG documentation uploads
│   ├── uploads/              # Incident logs
│   ├── chroma_db/            # Vector store
│   ├── test_logs/            # Sample test logs
│   └── test_docs/            # Sample documentation
├── scripts/                  # Utility scripts
│   ├── check_gemini_files.py # Check Gemini File API status
│   └── test_workflow.py      # Test LangGraph workflow
├── models/                   # ML models (reserved for future)
├── tests/                    # Test files (reserved for future)
├── infra/                    # Infrastructure config (optional)
└── README.md
```
