# LoggiTeck - Getting Started

## Prerequisites
- Python 3.9+
- Node.js 18+
- Google Gemini API Key

## Setup

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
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
cd frontend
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

## Usage

### Log Analysis
1. Go to the "Log Analysis" tab
2. Upload a platform log file (system logs)
3. Upload an application log file (IMS/EPC logs)
4. Click "Start Analysis"
5. View the analysis results and RCA report

### Knowledge Base Chat
1. Go to the "Knowledge Base" tab
2. Upload documentation (PDF or TXT files)
3. Ask questions about the uploaded documentation
4. The AI will retrieve relevant information from the knowledge base

## API Endpoints

- `GET /` - Welcome message
- `GET /health` - Health check
- `POST /api/upload` - Upload log files
- `POST /api/analyze` - Analyze logs and generate RCA
- `POST /api/ingest` - Ingest documents into knowledge base
- `POST /api/query` - Query the knowledge base

## Project Structure

```
loggiteck/
├── backend/
│   ├── app/
│   │   ├── agents/          # AI agents
│   │   ├── api/             # API endpoints
│   │   └── rag/             # RAG system
│   ├── main.py              # FastAPI entry point
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── services/        # API client
│   │   └── App.tsx
│   └── package.json
└── product_doc.md
```
