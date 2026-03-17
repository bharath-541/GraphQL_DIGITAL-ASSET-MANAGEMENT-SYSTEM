from graphene import ObjectType, String, Int


class UserObject(ObjectType):
    id    = String()
    name  = String()
    email = String()
    role  = String()   # admin | editor | viewer
