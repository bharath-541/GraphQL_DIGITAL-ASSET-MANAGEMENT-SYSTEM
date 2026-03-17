from graphene import ObjectType, String, Int


class AssetVersionLogObject(ObjectType):
    id             = String()
    asset_id       = String()
    version_number = Int()
    updated_at     = String()

    @staticmethod
    def resolve_version_number(root, info):
        return getattr(root, "versionNumber", None) or getattr(root, "version_number", None)

    @staticmethod
    def resolve_updated_at(root, info):
        return getattr(root, "updatedAt", None) or getattr(root, "updated_at", None)


def _to_obj(d) -> AssetVersionLogObject:
    obj = AssetVersionLogObject()
    obj.__dict__.update(dict(d))
    obj.version_number = dict(d).get("versionNumber") or dict(d).get("version_number")
    obj.updated_at     = dict(d).get("updatedAt")     or dict(d).get("updated_at")
    return obj
