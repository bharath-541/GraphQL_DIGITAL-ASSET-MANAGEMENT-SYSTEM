# Digital Asset Management System
### Case Study 26 — GraphQL & Graph DB | B.Tech CSE 2024–28 | Semester IV

A GraphQL API built with **FastAPI + Graphene + Neo4j AuraDB** to manage digital files, folders, access control, and versioning.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| API Framework | FastAPI |
| GraphQL Engine | Graphene (Python) |
| Database | Neo4j AuraDB (Cloud) |
| Language | Python 3.12 |
| GraphQL UI | GraphiQL (Browser) |

---

## Project Structure

```
GraphQL-Case_Study/
├── main.py                  # FastAPI app, GraphQL schema, GraphiQL UI
├── database.py              # Neo4j driver, Cypher helpers, constraints
├── models/
│   ├── user.py              # User node CRUD (Cypher)
│   ├── folder.py            # Folder node CRUD + hierarchy
│   ├── asset.py             # Asset CRUD + versioning + access
│   └── version_log.py       # AssetVersionLog queries
├── gql_types/
│   ├── user.py              # UserObject (GraphQL type)
│   ├── folder.py            # FolderObject (GraphQL type)
│   ├── asset.py             # AssetObject (GraphQL type)
│   ├── version_log.py       # AssetVersionLogObject (GraphQL type)
│   └── permission.py        # AccessPermissionObject (GraphQL type)
├── mutations/
│   ├── user.py              # CreateUser mutation
│   ├── folder.py            # CreateFolder mutation
│   └── asset.py             # UploadAsset, UpdateAsset, ArchiveAsset,
│                            # GrantAccess, DeleteAsset mutations
└── queries/
    └── root.py              # All GraphQL query resolvers
```

---

## Database Models (Neo4j Nodes)

### User
| Field | Type | Description |
|-------|------|-------------|
| id | String (UUID) | Unique identifier |
| name | String | Full name |
| email | String | Email address |
| role | String | `admin` / `editor` / `viewer` |

### Folder
| Field | Type | Description |
|-------|------|-------------|
| id | String (UUID) | Unique identifier |
| name | String | Folder name |
| parent_id | String | Parent folder ID (optional) |

### Asset
| Field | Type | Description |
|-------|------|-------------|
| id | String (UUID) | Unique identifier |
| fileName | String | File name |
| fileType | String | MIME type |
| version | Int | Auto-incremented version number |
| status | String | `active` / `archived` |

### AssetVersionLog
| Field | Type | Description |
|-------|------|-------------|
| id | String (UUID) | Unique identifier |
| asset_id | String | Reference to Asset |
| versionNumber | Int | Version at time of upload |
| updatedAt | String | ISO timestamp |

### Neo4j Relationships
```
(Asset)-[:STORED_IN]->(Folder)
(Asset)-[:HAS_VERSION]->(AssetVersionLog)
(User)-[:HAS_ACCESS {type}]->(Asset)
(Folder)-[:PARENT]->(Folder)
```

---

## Setup & Run

### 1. Install dependencies
```bash
pip install fastapi uvicorn graphene neo4j
```

### 2. Start the server
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 3. Open GraphiQL
```
http://localhost:8000/graphql
```

---

## GraphQL API Reference

### Queries

```graphql
# List all users
{ users { id name email role } }

# Get user by ID
{ user(id: "USER_ID") { id name email role } }

# List all folders
{ folders { id name } }

# Get folder by ID
{ folder(id: "FOLDER_ID") { id name } }

# List all assets
{ assets { id fileName fileType version status folderId } }

# Get asset by ID
{ asset(id: "ASSET_ID") { id fileName fileType version status } }

# Get version history of an asset
{ assetVersionHistory(assetId: "ASSET_ID") { id versionNumber updatedAt } }

# Get access permissions on an asset
{ assetPermissions(assetId: "ASSET_ID") { userId assetId accessType } }
```

### Mutations

```graphql
# Create a user (role: admin | editor | viewer)
mutation {
  createUser(input: { name: "Alice", email: "alice@example.com", role: "admin" }) {
    user { id name role }
  }
}

# Create a folder
mutation {
  createFolder(input: { name: "Projects" }) {
    folder { id name }
  }
}

# Create a sub-folder
mutation {
  createFolder(input: { name: "Images", parentFolderId: "FOLDER_ID" }) {
    folder { id name }
  }
}

# Upload an asset
mutation {
  uploadAsset(input: { folderId: "FOLDER_ID", fileName: "report.pdf", fileType: "application/pdf" }) {
    asset { id fileName version status }
  }
}

# Update an asset
mutation {
  updateAsset(id: "ASSET_ID", input: { fileName: "report_v2.pdf" }) {
    asset { id fileName version }
  }
}

# Grant access to a user (admin only)
mutation {
  grantAccess(input: {
    assetId: "ASSET_ID"
    userId: "USER_ID"
    accessType: "read"
    grantedBy: "ADMIN_USER_ID"
  }) {
    permission { userId assetId accessType }
  }
}

# Archive an asset (admin only)
mutation {
  archiveAsset(id: "ASSET_ID", userId: "ADMIN_USER_ID") {
    asset { id status }
  }
}

# Delete an asset (admin only)
mutation {
  deleteAsset(id: "ASSET_ID", userId: "ADMIN_USER_ID") {
    success message
  }
}
```

---

## Test Cases & Business Rules

### Test Case 1 — Access Validation
Only admin users can grant access to assets. Access type must be `read`, `write`, or `admin`.

```graphql
# ✅ Admin grants Bob read access
mutation {
  grantAccess(input: {
    assetId: "ASSET_ID", userId: "BOB_ID",
    accessType: "read", grantedBy: "ADMIN_ID"
  }) {
    permission { userId accessType }
  }
}

# ❌ Non-admin tries to grant access → ERROR
# "Role-based restriction: Only admin users can grant access."
```

---

### Test Case 2 — Version Increment Logic
Uploading a file with the same name into the same folder auto-increments the version number.

```graphql
# Upload logo.png → version: 1
# Upload logo.png again → version: 2
# Upload logo.png again → version: 3
mutation {
  uploadAsset(input: { folderId: "FOLDER_ID", fileName: "logo.png", fileType: "image/png" }) {
    asset { id fileName version }
  }
}
```

---

### Test Case 3 — Folder Hierarchy Validation
Uploading to a non-existent folder is blocked. Creating a sub-folder with a non-existent parent is blocked.

```graphql
# ❌ Upload to fake folder → ERROR
mutation {
  uploadAsset(input: { folderId: "fake-id", fileName: "test.pdf" }) {
    asset { id }
  }
}
# "Folder 'fake-id' not found. Please create the folder before uploading assets."

# ❌ Sub-folder with fake parent → ERROR
mutation {
  createFolder(input: { name: "Sub", parentFolderId: "fake-id" }) {
    folder { id }
  }
}
# "Folder hierarchy validation failed: Parent folder 'fake-id' does not exist."
```

---

### Test Case 4 — Role-Based Restriction
`archiveAsset`, `deleteAsset`, and `grantAccess` are restricted to `admin` role only.

```graphql
# ❌ Viewer tries to archive → ERROR
mutation {
  archiveAsset(id: "ASSET_ID", userId: "VIEWER_ID") {
    asset { id }
  }
}
# "Role-based restriction: Only admin users can archive assets."

# ❌ Viewer tries to delete → ERROR
mutation {
  deleteAsset(id: "ASSET_ID", userId: "VIEWER_ID") {
    success message
  }
}
# "Role-based restriction: Only admin users can delete assets."
```

---

### Test Case 5 — Archive Restriction
An archived asset cannot be modified.

```graphql
# Step 1: Archive the asset (admin)
mutation {
  archiveAsset(id: "ASSET_ID", userId: "ADMIN_ID") {
    asset { id status }
  }
}

# Step 2: ❌ Try to update it → ERROR
mutation {
  updateAsset(id: "ASSET_ID", input: { fileName: "new_name.pdf" }) {
    asset { id }
  }
}
# "Archive restriction: Cannot modify an archived asset. Restore the asset first."
```

---

### Test Case 6 — Asset History Maintained
Every upload creates an `AssetVersionLog` entry linked to the asset.

```graphql
{
  assetVersionHistory(assetId: "ASSET_ID") {
    id versionNumber updatedAt
  }
}
```

**Example Response:**
```json
{
  "data": {
    "assetVersionHistory": [
      { "id": "uuid-1", "versionNumber": 1, "updatedAt": "2026-03-16T16:41:38.630018" },
      { "id": "uuid-2", "versionNumber": 2, "updatedAt": "2026-03-16T16:45:12.112043" }
    ]
  }
}
```

---

## Sample End-to-End Flow

```
1. createUser (admin)        → get ADMIN_ID
2. createUser (viewer)       → get BOB_ID
3. createFolder              → get FOLDER_ID
4. createFolder (sub)        → get SUBFOLDER_ID  (uses FOLDER_ID as parent)
5. uploadAsset               → get ASSET_ID      (version: 1)
6. uploadAsset (same file)   → new ASSET_ID      (version: 2)
7. grantAccess               → Bob gets read access to asset
8. assetPermissions          → verify Bob's access
9. assetVersionHistory       → verify version log
10. updateAsset              → rename the file
11. archiveAsset             → status → archived
12. updateAsset (archived)   → ❌ blocked
13. deleteAsset (admin)      → success
```

---

## All Test Cases — Verified Results

| # | Test Case | Status |
|---|-----------|--------|
| 1 | Access Validation | ✅ Pass |
| 2 | Version Increment Logic | ✅ Pass |
| 3 | Folder Hierarchy Validation | ✅ Pass |
| 4 | Role-Based Restriction | ✅ Pass |
| 5 | Archive Restriction | ✅ Pass |
| 6 | Asset History Maintained | ✅ Pass |

---

*B.Tech CSE 2024–28 | GraphQL & Graph DB Case Study | Semester IV*
