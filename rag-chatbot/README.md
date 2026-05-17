# RAG Chatbot

A full-stack chatbot that scrapes a URL, stores chunked embeddings in MongoDB, and answers user questions using retrieved context passed to a Groq LLM.

## Setup

### Prerequisites
- Python 3.11+
- Node.js 18+
- MongoDB Atlas cluster
- Groq API key 

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
```

Fill in `backend/.env` with your credentials:

```
MONGO_URI=mongodb+srv://<user>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority
DB_NAME=rag_chatbot
COLLECTION_NAME=chunks
GROQ_API_KEY=<your_groq_api_key>
SCRAPE_URL=https://www.flipkart.com/pages/privacypolicy
TOP_K=5
SIMILARITY_THRESHOLD=0.35
```

```bash
uvicorn main:app --reload --port 8000
```

The server scrapes the URL and ingests chunks on first startup. Subsequent restarts skip ingestion if data already exists.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## How It Works

1. On startup, the backend scrapes `SCRAPE_URL`, splits the text into overlapping 500-word chunks, generates embeddings using `all-MiniLM-L6-v2`, and stores them in MongoDB.
2. On each `/chat` POST, the query is embedded, cosine similarity is computed against all stored chunks, and the top-K chunks above the similarity threshold are retrieved.
3. The query and retrieved chunks are sent to the Groq LLM (`llama3-8b-8192`), which returns a grounded answer.
4. If no chunk meets the similarity threshold, a static out-of-scope message is returned without calling the LLM.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `SCRAPE_URL` | — | URL to scrape on startup |
| `TOP_K` | 5 | Number of chunks to retrieve |
| `SIMILARITY_THRESHOLD` | 0.35 | Minimum cosine similarity to be considered relevant |
| `GROQ_API_KEY` | — | Groq API key |
| `MONGO_URI` | — | MongoDB connection string |
| `DB_NAME` | rag_chatbot | MongoDB database name |
| `COLLECTION_NAME` | chunks | MongoDB collection name |

## Run Order

```bash
# Terminal 1 — Backend
cd backend
venv\Scripts\activate
uvicorn main:app --reload --port 8000

# Terminal 2 — Frontend
cd frontend
npm run dev
```

Visit `http://localhost:5173`. The chatbot is ready once the backend logs **"Ingestion complete."**

## MongoDB Index (Optional Scaling)

No vector search index is required — cosine similarity is computed in Python directly. This keeps setup dependency-free (no Atlas Search tier required).

To scale later, add a MongoDB Atlas Vector Search index on the `embedding` field with `numDimensions: 384` (matching `all-MiniLM-L6-v2` output).
