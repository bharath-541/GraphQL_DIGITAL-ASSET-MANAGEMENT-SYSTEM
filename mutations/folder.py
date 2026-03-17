"""
mutations/folder.py — GraphQL mutation to create a Folder node in Neo4j.
Validates parent folder existence for hierarchy integrity.
"""
from graphene import Mutation, Field, String, InputObjectType
from models.folder import FolderModel
from gql_types.folder import FolderObject, _to_obj


class CreateFolderInput(InputObjectType):
    name              = String(required=True)
    parent_folder_id  = String()   # optional — creates [:PARENT] edge if given


class CreateFolder(Mutation):
    """
    Create a Folder node.
    If parentFolderId is provided, validates the parent exists and creates
    a hierarchical [:PARENT] relationship.
    """

    folder = Field(FolderObject)

    class Arguments:
        input = CreateFolderInput(required=True)

    @staticmethod
    def mutate(root, info, input):
        # Folder hierarchy validation
        if input.parent_folder_id and not FolderModel.exists(input.parent_folder_id):
            raise Exception(
                f"Folder hierarchy validation failed: "
                f"Parent folder '{input.parent_folder_id}' does not exist."
            )

        folder = FolderModel.create(
            name=input.name,
            parent_folder_id=input.parent_folder_id
        )
        if not folder:
            raise Exception("Failed to create folder.")
        return CreateFolder(folder=_to_obj(folder))
