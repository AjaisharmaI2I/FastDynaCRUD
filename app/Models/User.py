from uuid import uuid4
from datetime import datetime, timezone

class UserModel:
    @staticmethod
    def create_item(name: str, email: str):
        return {
            "id": str(uuid4()),
            "name": name,
            "email": email,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
