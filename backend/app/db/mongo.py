from pymongo import MongoClient
import os

# Get MongoDB URI from environment or use default
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")

client = MongoClient(MONGO_URI)

db = client["long_form_memory"]

users_col = db["users"]
conversations_col = db["conversations"]
turns_col = db["turns"]
memories_col = db["memories"]
