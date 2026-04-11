import json
from pymongo import MongoClient

uri = "mongodb+srv://sarfarazhussainwork_db_user:5XFlGDjJ2076FDKj@cluster0.snoicab.mongodb.net/Natwest"
client = MongoClient(uri)
db = client.get_default_database()

for name in db.list_collection_names():
    print(f"\n--- Collection: {name} ---")
    doc = db[name].find_one()
    print(doc)
