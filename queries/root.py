"""
queries/root.py — Root Query class for the Digital Asset Management GraphQL API.
"""
from graphene import ObjectType, List, Field, String
from database import run_query, run_single
from gql_types.user import UserObject
from gql_types.folder import FolderObject, _to_obj as folder_to_obj
from gql_types.asset import AssetObject, _to_asset_obj
from gql_types.version_log import AssetVersionLogObject, _to_obj as log_to_obj
from gql_types.permission import AccessPermissionObject
from models.user import UserModel
from models.folder import FolderModel
from models.asset import AssetModel
from models.version_log import VersionLogModel


def _user_obj(d) -> UserObject:
    obj = UserObject()
    obj.__dict__.update(dict(d))
    return obj


class Query(ObjectType):
    # ── User queries ──────────────────────────────────────────────────
    users = List(UserObject)
    user  = Field(UserObject, id=String(required=True))

    # ── Folder queries ─────────────────────────────────────────────────
    folders = List(FolderObject)
    folder  = Field(FolderObject, id=String(required=True))

    # ── Asset queries ──────────────────────────────────────────────────
    assets = List(AssetObject)
    asset  = Field(AssetObject, id=String(required=True))

    # ── Version history query ──────────────────────────────────────────
    asset_version_history = List(
        AssetVersionLogObject, asset_id=String(required=True)
    )

    # ── Permissions query ──────────────────────────────────────────────
    asset_permissions = List(
        AccessPermissionObject, asset_id=String(required=True)
    )

    # ── Resolvers ─────────────────────────────────────────────────────
    @staticmethod
    def resolve_users(root, info):
        return [_user_obj(u) for u in UserModel.get_all()]

    @staticmethod
    def resolve_user(root, info, id):
        u = UserModel.get_by_id(id)
        return _user_obj(u) if u else None

    @staticmethod
    def resolve_folders(root, info):
        return [folder_to_obj(f) for f in FolderModel.get_all()]

    @staticmethod
    def resolve_folder(root, info, id):
        f = FolderModel.get_by_id(id)
        return folder_to_obj(f) if f else None

    @staticmethod
    def resolve_assets(root, info):
        return [_to_asset_obj(a) for a in AssetModel.get_all()]

    @staticmethod
    def resolve_asset(root, info, id):
        a = AssetModel.get_by_id(id)
        return _to_asset_obj(a) if a else None

    @staticmethod
    def resolve_asset_version_history(root, info, asset_id):
        return [log_to_obj(v) for v in VersionLogModel.get_history(asset_id)]

    @staticmethod
    def resolve_asset_permissions(root, info, asset_id):
        rows = run_query(
            "MATCH (u:User)-[r:HAS_ACCESS]->(a:Asset {id:$id}) "
            "RETURN u.id AS user_id, a.id AS asset_id, r.type AS access_type",
            {"id": asset_id}
        )
        result = []
        for r in rows:
            perm = AccessPermissionObject()
            perm.user_id     = r["user_id"]
            perm.asset_id    = r["asset_id"]
            perm.access_type = r["access_type"]
            result.append(perm)
        return result
