"""
User node model — wraps Neo4j Cypher operations for User nodes.
"""
from database import run_query, run_single
import uuid


class UserModel:
    @staticmethod
    def create(name: str, email: str, role: str):
        uid = str(uuid.uuid4())
        row = run_single(
            "CREATE (u:User {id:$id, name:$name, email:$email, role:$role}) RETURN u",
            {"id": uid, "name": name, "email": email, "role": role}
        )
        return row["u"] if row else None

    @staticmethod
    def get_all():
        rows = run_query("MATCH (u:User) RETURN u")
        return [r["u"] for r in rows]

    @staticmethod
    def get_by_id(uid: str):
        row = run_single("MATCH (u:User {id:$id}) RETURN u", {"id": uid})
        return row["u"] if row else None
