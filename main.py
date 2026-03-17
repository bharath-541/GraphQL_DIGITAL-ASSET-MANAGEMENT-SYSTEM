"""
main.py — FastAPI entry point for the Digital Asset Management GraphQL API.

Project structure:
  database.py          Neo4j driver config & Cypher helpers
  models/              Cypher-based node operations (User, Folder, Asset, VersionLog)
  types/               Graphene GraphQL type definitions
  mutations/           GraphQL mutation classes (CreateUser, CreateFolder, UploadAsset, ...)
  queries/root.py      Root Query class with all resolvers
  main.py              FastAPI app & GraphQL schema mount  ← you are here
"""
import sys
import os
import json

# Ensure project root is on the path so all package imports resolve correctly
sys.path.insert(0, os.path.dirname(__file__))

from graphene import Schema, ObjectType
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

from database import setup_constraints
from queries.root import Query

from mutations.user import CreateUser
from mutations.folder import CreateFolder
from mutations.asset import (
    UploadAsset,
    UpdateAsset,
    ArchiveAsset,
    GrantAccess,
    DeleteAsset,
)


# ─────────────────────────────────────────────
# ROOT MUTATION
# ─────────────────────────────────────────────
class Mutation(ObjectType):
    # User
    create_user   = CreateUser.Field()

    # Folder
    create_folder = CreateFolder.Field()

    # Asset lifecycle
    upload_asset  = UploadAsset.Field()
    update_asset  = UpdateAsset.Field()
    archive_asset = ArchiveAsset.Field()
    delete_asset  = DeleteAsset.Field()

    # Access control
    grant_access  = GrantAccess.Field()


# ─────────────────────────────────────────────
# SCHEMA
# ─────────────────────────────────────────────
schema = Schema(query=Query, mutation=Mutation)

# ─────────────────────────────────────────────
# APP
# ─────────────────────────────────────────────
app = FastAPI(
    title="Digital Asset Management System",
    description="GraphQL API for managing digital files, folders, access control, and versioning using Neo4j.",
    version="1.0.0",
)

# Run DB constraint setup on startup
setup_constraints()

# GraphiQL HTML page
GRAPHIQL_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>GraphiQL</title>
    <style>
        html, body {
            height: 100%;
            margin: 0;
            overflow: hidden;
            width: 100%;
        }
        #graphiql {
            height: 100vh;
        }
    </style>
    <script crossorigin src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
    <script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
    <link rel="stylesheet" href="https://unpkg.com/graphiql@3/graphiql.min.css" />
    <script crossorigin src="https://unpkg.com/graphiql@3/graphiql.min.js"></script>
</head>
<body>
    <div id="graphiql">Loading...</div>
    <script>
        function graphQLFetcher(params) {
            return fetch('/graphql', {
                method: 'POST',
                headers: {
                    'Accept': 'application/json',
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(params),
            }).then(function(response) { return response.json(); });
        }
        ReactDOM.createRoot(document.getElementById('graphiql')).render(
            React.createElement(GraphiQL, { fetcher: graphQLFetcher })
        );
    </script>
</body>
</html>
"""

@app.get("/graphql", response_class=HTMLResponse)
async def graphiql_get():
    """Serve the GraphiQL interface."""
    return GRAPHIQL_HTML

@app.post("/graphql")
async def graphql_post(request: Request):
    """Handle GraphQL queries."""
    body = await request.json()
    query = body.get("query")
    variables = body.get("variables", {})
    operation_name = body.get("operationName")
    
    try:
        result = schema.execute(
            query,
            variable_values=variables,
            operation_name=operation_name
        )
        
        response = {"data": result.data}
        if result.errors:
            response["errors"] = [{"message": str(e)} for e in result.errors]
        
        return response
    except Exception as e:
        return {"errors": [{"message": str(e)}]}
