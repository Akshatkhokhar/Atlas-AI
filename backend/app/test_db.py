from app.db.mongo import users_col

def test_insert():
    users_col.insert_one({
        "_id": "backend_test_user"
    })
    print("Inserted user")

test_insert()
