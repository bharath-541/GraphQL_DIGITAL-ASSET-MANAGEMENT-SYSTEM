from graphene import ObjectType, String, Int, List


class AssetObject(ObjectType):
    id        = String()
    file_name = String()
    file_type = String()
    version   = Int()
    status    = String()    # active | archived
    folder_id = String()
    version_history = List(lambda: __import__('gql_types.version_log', fromlist=['AssetVersionLogObject']).AssetVersionLogObject)

    @staticmethod
    def resolve_file_name(root, info):
        return getattr(root, "fileName", None) or getattr(root, "file_name", None)

    @staticmethod
    def resolve_file_type(root, info):
        return getattr(root, "fileType", None) or getattr(root, "file_type", None)

    @staticmethod
    def resolve_version_history(root, info):
        from gql_types.version_log import AssetVersionLogObject, _to_obj
        from database import run_query
        rows = run_query(
            "MATCH (:Asset {id:$id})-[:HAS_VERSION]->(v:AssetVersionLog) "
            "RETURN v ORDER BY v.versionNumber",
            {"id": root.id}
        )
        return [_to_obj(r["v"]) for r in rows]


def _to_asset_obj(d: dict) -> AssetObject:
    """Convert a plain dict (with camelCase Neo4j keys) to AssetObject."""
    obj = AssetObject()
    obj.__dict__.update(d)
    # Map camelCase → snake_case for GraphQL resolution
    obj.file_name = d.get("fileName") or d.get("file_name")
    obj.file_type = d.get("fileType") or d.get("file_type")
    obj.folder_id = d.get("folder_id")
    return obj
