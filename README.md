# Insighta - AI Research Assistant

Insighta is a full-stack retrieval-augmented generation (RAG) application that lets users study PDF documents and YouTube videos through an AI-powered chat interface. Answers are grounded in uploaded sources and include PDF page or YouTube timestamp citations.

This project was developed as a college full-stack AI application to demonstrate document processing, vector search, conversational AI, and modern web development.

## Key Features

- Upload and process PDF documents
- Add YouTube videos using their URLs
- Select specific sources for a question
- Ask natural-language questions using RAG
- Receive source citations with page numbers or timestamps
- Maintain chat history in memory and optionally in Supabase
- View uploaded sources and remove sources
- Get answers from context retrieved using FAISS

## Technology Stack

| Area | Technology |
|---|---|
| Frontend | React 19, Vite, Tailwind CSS 4, Axios |
| Backend | Python, FastAPI, Uvicorn |
| AI Framework | LangChain |
| Language Model | Google Gemini |
| Embeddings | Google Generative AI Embeddings |
| Vector Database | FAISS |
| PDF Processing | PyMuPDF |
| YouTube Data | YouTube Transcript API |
| Optional Persistence | Supabase and PostgreSQL |

## How It Works

1. A PDF or YouTube URL is sent to the FastAPI backend.
2. PDF text or video transcript text is cleaned and divided into chunks.
3. Google embeddings are generated for each chunk.
4. The chunks are stored in a FAISS vector database.
5. A user question is converted into a retrieval query.
6. The most relevant chunks are retrieved and passed to Gemini.
7. The model generates an answer with citations to the source content.

---

## Prerequisites

- Python 3.10 or later
- Node.js 18 or later
- npm
- A Google AI API key for Gemini embeddings and responses
- Optional: a Supabase project for persistent chat and source data

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Rachit-Yogi/Insighta.git
cd Insighta
```

### 2. Create the Backend Environment

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create `backend/.env`:

```env
GOOGLE_API_KEY=your_google_api_key
HUGGINGFACE_API_KEY=optional
MISTRAL_API_KEY=optional
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_anon_key
```

`GOOGLE_API_KEY` is required for normal RAG queries. The Hugging Face and Mistral values are retained for provider compatibility, but the active LLM configuration uses Google Gemini. Supabase settings are optional; chat remains available in memory if persistence is not configured.

## Running the Project

Open one terminal for the backend:

```powershell
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open another terminal for the frontend:

```powershell
cd frontend
npm install
npm run dev
```

Then open:

- Frontend: http://localhost:5173
- Backend documentation: http://127.0.0.1:8000/docs
- Backend health: http://127.0.0.1:8000/api/health

The Vite development server forwards requests beginning with `/api` to the FastAPI backend.

## Project Structure

```text
Insighta/
├── backend/app/
│   ├── chains/        # Query resolution and response validation
│   ├── core/          # Configuration and database setup
│   ├── models/        # Pydantic schemas
│   ├── routes/        # FastAPI API routes
│   ├── services/      # PDF, YouTube, embeddings, LLM, and chat logic
│   └── utils/         # Source and citation helpers
├── frontend/src/
│   ├── api/           # Axios API client
│   ├── components/    # React interface components
│   ├── hooks/         # Source and chat hooks
│   └── utils/         # Formatting helpers
├── supabase/schema.sql
└── README.md
```

## Supabase Setup

Supabase is optional, but it enables persistent chat and source information.

1. Create a Supabase project.
2. Open the SQL Editor.
3. Run [`supabase/schema.sql`](supabase/schema.sql).
4. Add the project URL and key to `backend/.env`.

## Available API Routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/api/health` | Check backend status |
| POST | `/api/upload` | Upload and process a PDF |
| POST | `/api/youtube` | Add a YouTube transcript |
| GET | `/api/sources` | List active sources |
| POST | `/api/sources/select` | Select sources for querying |
| POST | `/api/query` | Send a RAG chat question |

FastAPI also provides interactive Swagger documentation at `/docs`.

## Building for Production

```powershell
cd frontend
npm run build
```

The generated static files are placed in `frontend/dist`.

## Current Limitations

- Vector data is stored in the running backend process unless an external index implementation is added.
- Uploaded YouTube availability depends on transcript access.
- The active model and API provider require a valid API key and network access.
- Supabase tables do not enable Row Level Security in the supplied schema.
- This project is designed for local development and a college demo rather than public deployment.

## Future Improvements

- Persistent FAISS index storage
- User authentication and private chat sessions
- Source deletion and reprocessing controls
- Streaming chat responses
- Docker deployment
- Unit and integration tests
- Cloud vector database support
- Citation confidence indicators

## License

MIT License
