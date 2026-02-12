from pymongo import MongoClient
import os
from dotenv import load_dotenv
import ssl

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")

try:
    client = MongoClient(
        MONGO_URI,
        tls=True,
        tlsAllowInvalidCertificates=True,
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=5000
    )
    client.admin.command('ping')
    print("MongoDB connected successfully (SSL verification disabled)")
except Exception as e:
    print(f"MongoDB connection error: {e}")
    client = MongoClient("mongodb://localhost:27017")

db = client["atlas_ai"]

users_col = db["users"]
conversations_col = db["conversations"]
turns_col = db["turns"]
memories_col = db["memories"]
