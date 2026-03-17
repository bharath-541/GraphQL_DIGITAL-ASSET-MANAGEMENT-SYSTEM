"""
Folder node model — wraps Neo4j Cypher operations for Folder nodes.
Supports hierarchical folder structure via [:PARENT] relationships.
"""
from database import run_query, run_single
import uuid


class FolderModel:
    @staticmethod
    def create(name: str, parent_folder_id: str = None):
        fid = str(uuid.uuid4())
        if parent_folder_id:
            row = run_single(
                "CREATE (f:Folder {id:$id, name:$name, parent_id:$pid}) "
                "WITH f "
                "MATCH (p:Folder {id:$pid}) "
                "CREATE (f)-[:PARENT]->(p) "
                "RETURN f",
                {"id": fid, "name": name, "pid": parent_folder_id}
            )
        else:
            row = run_single(
                "CREATE (f:Folder {id:$id, name:$name}) RETURN f",
                {"id": fid, "name": name}
            )
        return row["f"] if row else None

    @staticmethod
    def get_all():
        rows = run_query("MATCH (f:Folder) RETURN f")
        return [r["f"] for r in rows]

    @staticmethod
    def get_by_id(fid: str):
        row = run_single("MATCH (f:Folder {id:$id}) RETURN f", {"id": fid})
        return row["f"] if row else None

    @staticmethod
    def exists(fid: str) -> bool:
        return FolderModel.get_by_id(fid) is not None
