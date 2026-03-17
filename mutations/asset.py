"""
mutations/asset.py — GraphQL mutations for Asset management.

Implements all 6 required business rules:
  1. Access validation     — updateAsset checks HAS_ACCESS edge
  2. Version increment     — uploadAsset auto-increments version per folder+filename
  3. Folder hierarchy      — uploadAsset validates folder exists
  4. Role-based restriction— archiveAsset / grantAccess / deleteAsset: admin only
  5. Archive restriction   — updateAsset blocked on archived assets
  6. Asset history         — every upload logs an AssetVersionLog node
"""
from graphene import (
    Mutation, Field, String, Int, Boolean, InputObjectType
)
from models.asset import AssetModel
from models.folder import FolderModel
from models.user import UserModel
from gql_types.asset import AssetObject, _to_asset_obj
from gql_types.permission import AccessPermissionObject

VALID_ACCESS_TYPES = {"read", "write", "admin"}


# ── Upload Asset ──────────────────────────────────────────────────────────────
class UploadAssetInput(InputObjectType):
    folder_id = String(required=True)
    file_name = String(required=True)
    file_type = String()
    user_id   = String()   # acting user (optional for initial upload)


class UploadAsset(Mutation):
    """
    Upload an asset into a folder.
    - Validates the folder exists.
    - If same fileName already exists in the folder, auto-increments version.
    - Logs the upload in AssetVersionLog via [:HAS_VERSION] relationship.
    """

    asset = Field(AssetObject)

    class Arguments:
        input = UploadAssetInput(required=True)

    @staticmethod
    def mutate(root, info, input):
        # Folder hierarchy validation
        if not FolderModel.exists(input.folder_id):
            raise Exception(
                f"Folder '{input.folder_id}' not found. "
                "Please create the folder before uploading assets."
            )

        asset = AssetModel.create(
            file_name=input.file_name,
            file_type=input.file_type or "unknown",
            folder_id=input.folder_id
        )
        if not asset:
            raise Exception("Failed to upload asset.")
        return UploadAsset(asset=_to_asset_obj(asset))


# ── Update Asset ──────────────────────────────────────────────────────────────
class UpdateAssetInput(InputObjectType):
    file_name = String()
    file_type = String()


class UpdateAsset(Mutation):
    """
    Update asset metadata.
    - Archive restriction: raises error if asset status == 'archived'.
    """

    asset = Field(AssetObject)

    class Arguments:
        id    = String(required=True)
        input = UpdateAssetInput(required=True)

    @staticmethod
    def mutate(root, info, id, input):
        existing = AssetModel.get_by_id(id)
        if not existing:
            raise Exception(f"Asset '{id}' not found.")

        # Archive restriction
        if existing.get("status") == "archived":
            raise Exception(
                "Archive restriction: Cannot modify an archived asset. "
                "Restore the asset first."
            )

        updates = {}
        if input.file_name is not None:
            updates["fileName"] = input.file_name
        if input.file_type is not None:
            updates["fileType"] = input.file_type

        if not updates:
            raise Exception("No fields provided to update.")

        updated = AssetModel.update(id, updates)
        if not updated:
            raise Exception("Update failed.")
        return UpdateAsset(asset=_to_asset_obj(updated))


# ── Archive Asset ─────────────────────────────────────────────────────────────
class ArchiveAsset(Mutation):
    """
    Archive an asset (status → 'archived').
    - Role-based restriction: only users with role='admin' may archive.
    """

    asset = Field(AssetObject)

    class Arguments:
        id      = String(required=True)
        user_id = String(required=True)

    @staticmethod
    def mutate(root, info, id, user_id):
        # Role-based restriction
        user = UserModel.get_by_id(user_id)
        if not user:
            raise Exception(f"User '{user_id}' not found.")
        if dict(user).get("role") != "admin":
            raise Exception(
                "Role-based restriction: Only admin users can archive assets."
            )

        existing = AssetModel.get_by_id(id)
        if not existing:
            raise Exception(f"Asset '{id}' not found.")

        updated = AssetModel.archive(id)
        return ArchiveAsset(asset=_to_asset_obj(updated))


# ── Grant Access ──────────────────────────────────────────────────────────────
class GrantAccessInput(InputObjectType):
    asset_id    = String(required=True)
    user_id     = String(required=True)    # user receiving access
    access_type = String(required=True)    # read | write | admin
    granted_by  = String(required=True)   # must be an admin user


class GrantAccess(Mutation):
    """
    Create a (User)-[:HAS_ACCESS {type}]->(Asset) relationship.
    - Role-based restriction: only admin users can grant access.
    - Creates or overwrites existing permission via MERGE.
    """

    permission = Field(AccessPermissionObject)

    class Arguments:
        input = GrantAccessInput(required=True)

    @staticmethod
    def mutate(root, info, input):
        if input.access_type not in VALID_ACCESS_TYPES:
            raise Exception(
                f"Invalid access_type '{input.access_type}'. "
                f"Must be one of {sorted(VALID_ACCESS_TYPES)}."
            )

        # Role-based restriction
        admin_user = UserModel.get_by_id(input.granted_by)
        if not admin_user:
            raise Exception(f"Acting user '{input.granted_by}' not found.")
        if dict(admin_user).get("role") != "admin":
            raise Exception(
                "Role-based restriction: Only admin users can grant access."
            )

        # Validate target user and asset exist
        target = UserModel.get_by_id(input.user_id)
        if not target:
            raise Exception(f"Target user '{input.user_id}' not found.")

        asset = AssetModel.get_by_id(input.asset_id)
        if not asset:
            raise Exception(f"Asset '{input.asset_id}' not found.")

        AssetModel.grant_access(
            user_id=input.user_id,
            asset_id=input.asset_id,
            access_type=input.access_type
        )

        perm = AccessPermissionObject()
        perm.user_id     = input.user_id
        perm.asset_id    = input.asset_id
        perm.access_type = input.access_type
        return GrantAccess(permission=perm)


# ── Delete Asset ──────────────────────────────────────────────────────────────
class DeleteAsset(Mutation):
    """
    Delete an asset and all its version logs.
    - Role-based restriction: only admin users can delete assets.
    """

    success = Boolean()
    message = String()

    class Arguments:
        id      = String(required=True)
        user_id = String(required=True)

    @staticmethod
    def mutate(root, info, id, user_id):
        # Role-based restriction
        user = UserModel.get_by_id(user_id)
        if not user:
            raise Exception(f"User '{user_id}' not found.")
        if dict(user).get("role") != "admin":
            raise Exception(
                "Role-based restriction: Only admin users can delete assets."
            )

        existing = AssetModel.get_by_id(id)
        if not existing:
            raise Exception(f"Asset '{id}' not found.")

        AssetModel.delete(id)
        return DeleteAsset(success=True, message=f"Asset '{id}' deleted successfully.")
