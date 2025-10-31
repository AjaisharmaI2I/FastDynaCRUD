from uuid import uuid4
from datetime import datetime, timezone

class UserModel:
    @staticmethod
    def create_item(name: str, email: str, password: str):
        created_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")   
        return {
            "id": str(uuid4()),
            "name": name,
            "email": email,
            "password": password,
            "created_at": created_at
        }
