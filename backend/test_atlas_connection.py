"""
Test MongoDB Atlas connection
"""
from app.db.mongo import client, db, conversations_col, turns_col, memories_col
from dotenv import load_dotenv
import os

load_dotenv()

def test_atlas_connection():
    """Test if we can connect to MongoDB Atlas"""
    print("=" * 60)
    print("Testing MongoDB Atlas Connection")
    print("=" * 60)
    print()
    
    # Get connection string (hide password)
    mongo_uri = os.getenv("MONGO_URI", "")
    if mongo_uri:
        # Hide password in display
        display_uri = mongo_uri.split("@")[1] if "@" in mongo_uri else mongo_uri
        print(f"Connecting to: ...@{display_uri}")
    else:
        print("❌ No MONGO_URI found in .env file")
        return False
    
    print()
    
    try:
        # Test connection with ping
        client.admin.command('ping')
        print("✅ Successfully connected to MongoDB Atlas!")
        print()
        
        # Show database info
        print(f"Database: {db.name}")
        print()
        
        # List collections
        collections = db.list_collection_names()
        print(f"Collections: {collections}")
        print()
        
        # Show document counts
        print("Document counts:")
        print(f"  - conversations: {conversations_col.count_documents({})}")
        print(f"  - turns: {turns_col.count_documents({})}")
        print(f"  - memories: {memories_col.count_documents({})}")
        print()
        
        print("=" * 60)
        print("✅ MongoDB Atlas is ready to use!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print("❌ Failed to connect to MongoDB Atlas")
        print()
        print(f"Error: {str(e)}")
        print()
        print("Common issues:")
        print("1. Check your connection string in .env")
        print("2. Verify your IP address is whitelisted in Atlas")
        print("3. Check username and password are correct")
        print("4. Ensure network access is configured")
        print()
        return False

if __name__ == "__main__":
    test_atlas_connection()
