import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()


def get_collection():
    client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"), serverSelectionTimeoutMS=5000)
    return client[os.getenv("MONGO_DB", "user_data_db")]["users"]
