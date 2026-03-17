from graphene import ObjectType, String, Int, List, Field
from database import run_query


class FolderObject(ObjectType):
    id        = String()
    name      = String()
    parent_id = String()
    children  = List(lambda: FolderObject)
    assets    = List(lambda: __import__('gql_types.asset', fromlist=['AssetObject']).AssetObject)

    @staticmethod
    def resolve_children(root, info):
        rows = run_query(
            "MATCH (child:Folder)-[:PARENT]->(:Folder {id:$id}) RETURN child",
            {"id": root.id}
        )
        return [_to_obj(r["child"]) for r in rows]

    @staticmethod
    def resolve_assets(root, info):
        from gql_types.asset import AssetObject, _to_asset_obj
        rows = run_query(
            "MATCH (a:Asset)-[:STORED_IN]->(:Folder {id:$id}) RETURN a",
            {"id": root.id}
        )
        results = []
        for r in rows:
            asset = dict(r["a"])
            asset["folder_id"] = root.id
            results.append(_to_asset_obj(asset))
        return results


def _to_obj(d):
    """Convert a Neo4j node dict to a FolderObject."""
    obj = FolderObject()
    obj.__dict__.update(dict(d))
    return obj
