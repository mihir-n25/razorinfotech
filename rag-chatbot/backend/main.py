import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from database import connect_db, close_db, get_collection
from scraper import scrape_url, chunk_text
from embedder import embed_texts, embed_query
from retriever import retrieve_top_k
from llm import get_llm_response, enhance_query

load_dotenv()

SCRAPE_URL = os.getenv("SCRAPE_URL", "")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    await ingest_url(SCRAPE_URL)
    yield
    await close_db()


app = FastAPI(title="RAG Chatbot API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def ingest_url(url: str):
    collection = get_collection()
    
    # Check if we already have chunks for THIS url
    existing_for_url = await collection.count_documents({"source_url": url})
    if existing_for_url > 0:
        print(f"URL already ingested: {url}. Skipping scraping.")
        return

    # If it's a new URL, clear the old data to keep the context clean
    print("Clearing old data and ingesting new URL...")
    await collection.delete_many({})

    print(f"Scraping: {url}")
    raw_text, metadata = scrape_url(url)
    chunks = chunk_text(raw_text, metadata=metadata, chunk_size=500, overlap=50)
    print(f"Total chunks: {len(chunks)}")

    embeddings = embed_texts(chunks)
    documents = [
        {
            "text": chunk, 
            "embedding": embedding, 
            "source_url": url, 
            "domain": metadata.get("domain", ""),
            "title": metadata.get("title", "")
        }
        for chunk, embedding in zip(chunks, embeddings)
    ]

    await collection.insert_many(documents)
    print("Ingestion complete.")


class ChatRequest(BaseModel):
    query: str


class ChatResponse(BaseModel):
    answer: str


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    collection = get_collection()
    sample_doc = await collection.find_one({}, {"domain": 1, "title": 1})
    context_info = ""
    if sample_doc:
        domain = sample_doc.get("domain", "")
        title = sample_doc.get("title", "")
        context_info = f"{title} ({domain})"

    enhanced_query = enhance_query(query, context_info)
    query_embedding = embed_query(enhanced_query)
    relevant_chunks = await retrieve_top_k(query_embedding)
    answer = get_llm_response(query, enhanced_query, relevant_chunks)

    return ChatResponse(answer=answer)


@app.get("/health")
async def health():
    return {"status": "ok"}
