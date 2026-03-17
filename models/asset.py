"""
Asset node model — wraps Neo4j Cypher operations for Asset nodes.
Handles versioning logic and relationships:
  - (Asset)-[:STORED_IN]->(Folder)
  - (Asset)-[:HAS_VERSION]->(AssetVersionLog)
  - (User)-[:HAS_ACCESS {type}]->(Asset)
"""
from database import run_query, run_single
from datetime import datetime
import uuid


class AssetModel:
    @staticmethod
    def get_latest_version(file_name: str, folder_id: str) -> int:
        """Return the highest version number for an asset with the same name in a folder."""
        row = run_single(
            "MATCH (a:Asset {fileName:$fn})-[:STORED_IN]->(:Folder {id:$fid}) "
            "RETURN a.version AS version ORDER BY a.version DESC LIMIT 1",
            {"fn": file_name, "fid": folder_id}
        )
        return row["version"] if row else 0

    @staticmethod
    def create(file_name: str, file_type: str, folder_id: str):
        new_version = AssetModel.get_latest_version(file_name, folder_id) + 1
        now    = datetime.utcnow().isoformat()
        aid    = str(uuid.uuid4())
        log_id = str(uuid.uuid4())

        row = run_single(
            "CREATE (a:Asset {id:$aid, fileName:$fn, fileType:$ft, "
            "                 version:$ver, status:'active'}) "
            "WITH a "
            "MATCH (f:Folder {id:$fid}) "
            "CREATE (a)-[:STORED_IN]->(f) "
            "WITH a "
            "CREATE (v:AssetVersionLog {id:$lid, asset_id:$aid, "
            "                           versionNumber:$ver, updatedAt:$now}) "
            "CREATE (a)-[:HAS_VERSION]->(v) "
            "RETURN a",
            {"aid": aid, "fn": file_name, "ft": file_type or "unknown",
             "ver": new_version, "fid": folder_id, "lid": log_id, "now": now}
        )
        if row:
            asset = dict(row["a"])
            asset["folder_id"] = folder_id
            return asset
        return None

    @staticmethod
    def get_all():
        rows = run_query(
            "MATCH (a:Asset)-[:STORED_IN]->(f:Folder) "
            "RETURN a, f.id AS folder_id"
        )
        result = []
        for r in rows:
            asset = dict(r["a"])
            asset["folder_id"] = r["folder_id"]
            result.append(asset)
        return result

    @staticmethod
    def get_by_id(aid: str):
        row = run_single(
            "MATCH (a:Asset {id:$id})-[:STORED_IN]->(f:Folder) "
            "RETURN a, f.id AS folder_id",
            {"id": aid}
        )
        if row:
            asset = dict(row["a"])
            asset["folder_id"] = row["folder_id"]
            return asset
        return None

    @staticmethod
    def update(aid: str, updates: dict):
        set_clause = ", ".join([f"a.{k} = ${k}" for k in updates])
        row = run_single(
            f"MATCH (a:Asset {{id:$id}})-[:STORED_IN]->(f:Folder) "
            f"SET {set_clause} "
            f"RETURN a, f.id AS folder_id",
            {"id": aid, **updates}
        )
        if row:
            asset = dict(row["a"])
            asset["folder_id"] = row["folder_id"]
            return asset
        return None

    @staticmethod
    def archive(aid: str):
        row = run_single(
            "MATCH (a:Asset {id:$id})-[:STORED_IN]->(f:Folder) "
            "SET a.status = 'archived' "
            "RETURN a, f.id AS folder_id",
            {"id": aid}
        )
        if row:
            asset = dict(row["a"])
            asset["folder_id"] = row["folder_id"]
            return asset
        return None

    @staticmethod
    def delete(aid: str):
        run_query(
            "MATCH (a:Asset {id:$id}) "
            "OPTIONAL MATCH (a)-[:HAS_VERSION]->(v:AssetVersionLog) "
            "DETACH DELETE a, v",
            {"id": aid}
        )

    @staticmethod
    def grant_access(user_id: str, asset_id: str, access_type: str):
        run_query(
            "MATCH (u:User {id:$uid}), (a:Asset {id:$aid}) "
            "MERGE (u)-[r:HAS_ACCESS]->(a) "
            "SET r.type = $atype",
            {"uid": user_id, "aid": asset_id, "atype": access_type}
        )
