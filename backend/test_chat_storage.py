"""
Test script to verify chat history is being stored in MongoDB
"""
from app.db.mongo import conversations_col, turns_col, memories_col
from datetime import datetime

def test_database_connection():
    """Test if we can connect to MongoDB"""
    try:
        # Try to ping the database
        conversations_col.database.client.admin.command('ping')
        print("✓ Successfully connected to MongoDB")
        return True
    except Exception as e:
        print(f"✗ Failed to connect to MongoDB: {e}")
        return False

def show_conversations():
    """Display all conversations in the database"""
    try:
        conversations = list(conversations_col.find())
        print(f"\n📊 Found {len(conversations)} conversation(s)")
        
        for conv in conversations:
            print(f"\nConversation ID: {conv['_id']}")
            print(f"User ID: {conv['user_id']}")
            print(f"Created: {conv.get('created_at', 'N/A')}")
            print(f"Updated: {conv.get('updated_at', 'N/A')}")
            
            # Get turns for this conversation
            turns = list(turns_col.find({"conversation_id": str(conv['_id'])}).sort("timestamp", 1))
            print(f"Turns: {len(turns)}")
            
            for i, turn in enumerate(turns, 1):
                print(f"  {i}. [{turn['role']}] {turn['content'][:50]}...")
                
    except Exception as e:
        print(f"✗ Error fetching conversations: {e}")

def show_memories():
    """Display all memories in the database"""
    try:
        memories = list(memories_col.find())
        print(f"\n🧠 Found {len(memories)} memory/memories")
        
        for mem in memories:
            status = "✓ Active" if mem.get('is_active', False) else "✗ Inactive"
            print(f"\n{status} - {mem.get('type', 'unknown')}")
            print(f"  Key: {mem.get('key', 'N/A')}")
            print(f"  Value: {mem.get('value', 'N/A')}")
            print(f"  Confidence: {mem.get('confidence', 0.0)}")
            
    except Exception as e:
        print(f"✗ Error fetching memories: {e}")

def clear_all_data():
    """Clear all data from the database (use with caution!)"""
    response = input("\n⚠️  Are you sure you want to clear ALL data? (yes/no): ")
    if response.lower() == 'yes':
        try:
            conversations_col.delete_many({})
            turns_col.delete_many({})
            memories_col.delete_many({})
            print("✓ All data cleared successfully")
        except Exception as e:
            print(f"✗ Error clearing data: {e}")
    else:
        print("Cancelled")

if __name__ == "__main__":
    print("=" * 60)
    print("MongoDB Chat Storage Test")
    print("=" * 60)
    
    if test_database_connection():
        show_conversations()
        show_memories()
        
        print("\n" + "=" * 60)
        print("Options:")
        print("  1. Refresh display")
        print("  2. Clear all data")
        print("  3. Exit")
        print("=" * 60)
        
        choice = input("\nEnter choice (1-3): ")
        
        if choice == "1":
            show_conversations()
            show_memories()
        elif choice == "2":
            clear_all_data()
        else:
            print("Exiting...")
