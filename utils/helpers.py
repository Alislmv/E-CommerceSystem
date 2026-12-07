from datetime import datetime
import uuid

def uniqueID():
    return uuid.uuid4().hex[:8]

def createAt():
    return datetime.now().isoformat()