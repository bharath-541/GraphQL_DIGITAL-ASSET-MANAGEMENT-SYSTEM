from graphene import ObjectType, String


class AccessPermissionObject(ObjectType):
    user_id     = String()
    asset_id    = String()
    access_type = String()   # read | write | admin
