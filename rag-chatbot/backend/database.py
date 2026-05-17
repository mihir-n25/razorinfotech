import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "rag_chatbot")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "chunks")

client: AsyncIOMotorClient = None
db = None
collection = None


async def connect_db():
    global client, db, collection
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]


async def close_db():
    if client:
        client.close()


def get_collection():
    return collection
