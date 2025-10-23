from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
import os


class MongoDB:
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        
    def connect_to_mongo(self):
        # Read MongoDB connection string from environment variable
        mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017/vps_db")
        self.client = AsyncIOMotorClient(mongo_url)
        
    def close_mongo_connection(self):
        if self.client:
            self.client.close()


# Create a global instance
mongodb = MongoDB()