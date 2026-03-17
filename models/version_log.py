"""
AssetVersionLog node model — records every uploaded version of an asset.
Linked via (Asset)-[:HAS_VERSION]->(AssetVersionLog)
"""
from database import run_query


class VersionLogModel:
    @staticmethod
    def get_history(asset_id: str):
        rows = run_query(
            "MATCH (:Asset {id:$id})-[:HAS_VERSION]->(v:AssetVersionLog) "
            "RETURN v ORDER BY v.versionNumber",
            {"id": asset_id}
        )
        return [r["v"] for r in rows]
