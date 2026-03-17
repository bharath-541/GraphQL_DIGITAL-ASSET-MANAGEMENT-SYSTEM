"""
mutations/user.py — GraphQL mutation to create a User node in Neo4j.
"""
from graphene import Mutation, Field, String, InputObjectType
from models.user import UserModel
from gql_types.user import UserObject

VALID_ROLES = {"admin", "editor", "viewer"}


def _to_obj(d) -> UserObject:
    obj = UserObject()
    obj.__dict__.update(dict(d))
    return obj


class CreateUserInput(InputObjectType):
    name  = String(required=True)
    email = String(required=True)
    role  = String(required=True)   # admin | editor | viewer


class CreateUser(Mutation):
    """Create a new User node. Role must be: admin | editor | viewer."""

    user = Field(UserObject)

    class Arguments:
        input = CreateUserInput(required=True)

    @staticmethod
    def mutate(root, info, input):
        if input.role not in VALID_ROLES:
            raise Exception(
                f"Invalid role '{input.role}'. Must be one of {sorted(VALID_ROLES)}."
            )
        user = UserModel.create(
            name=input.name, email=input.email, role=input.role
        )
        if not user:
            raise Exception("Failed to create user.")
        return CreateUser(user=_to_obj(user))
