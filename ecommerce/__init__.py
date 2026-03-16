import mongoengine
from django.conf import settings

# Connect MongoEngine to MongoDB when Django starts.
# This runs once; all Document subclasses share this connection.
mongoengine.connect(
    db=settings.MONGO_DB_NAME,
    host=settings.MONGO_URI,
)
