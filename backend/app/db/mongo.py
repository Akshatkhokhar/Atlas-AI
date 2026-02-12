from pymongo import MongoClient
import os
from dotenv import load_dotenv
import ssl

# Load environment variables
load_dotenv()

# Get MongoDB URI from environment or use default
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")

# Fix for Python 3.13 SSL issues with MongoDB Atlas
# Create SSL context that works with Python 3.13
try:
    # Try with SSL verification disabled (development only)
    client = MongoClient(
        MONGO_URI,
        tls=True,
        tlsAllowInvalidCertificates=True,
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=5000
    )
    # Test connection
    client.admin.command('ping')
    print("MongoDB connected successfully (SSL verification disabled)")
except Exception as e:
    print(f"MongoDB connection error: {e}")
    # Fallback to local MongoDB
    client = MongoClient("mongodb://localhost:27017")

# Use the database name from the connection string or default to "long_form_memory"
# For Atlas, the database name is specified in the connection string
db = client["atlas_ai"]  # Changed to match your Atlas connection string

users_col = db["users"]
conversations_col = db["conversations"]
turns_col = db["turns"]
memories_col = db["memories"]
