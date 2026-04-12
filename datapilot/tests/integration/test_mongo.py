from pymongo import MongoClient

uri = "mongodb+srv://sarfarazhussainwork_db_user:5XFlGDjJ2076FDKj@cluster0.snoicab.mongodb.net/Natwest"
client = MongoClient(uri, serverSelectionTimeoutMS=5000)
try:
    print("Testing ping...")
    client.admin.command('ping')
    print("Ping success!")
    db = client.get_default_database()
    print(f"Default DB: {db.name}")
except Exception as e:
    print(f"Error: {e}")
