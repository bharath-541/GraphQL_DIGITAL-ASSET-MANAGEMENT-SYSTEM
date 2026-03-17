from neo4j import GraphDatabase

# ─────────────────────────────────────────────
# NEO4J CONNECTION CONFIGURATION
# ─────────────────────────────────────────────
NEO4J_URI  = "neo4j+s://11435d35.databases.neo4j.io"
NEO4J_USER = "11435d35"
NEO4J_PASS = "SUutcf7la_NSV0ljDESQrlnpIDfF-L7CWW0fid10cac"

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASS))


# ─────────────────────────────────────────────
# QUERY HELPERS
# ─────────────────────────────────────────────
def run_query(cypher: str, params: dict = None):
    """Execute a Cypher query and return a list of record dicts."""
    with driver.session() as session:
        result = session.run(cypher, params or {})
        return [dict(record) for record in result]


def run_single(cypher: str, params: dict = None):
    """Execute a Cypher query and return the first record dict, or None."""
    rows = run_query(cypher, params)
    return rows[0] if rows else None


# ─────────────────────────────────────────────
# ENSURE UNIQUENESS CONSTRAINTS ON STARTUP
# ─────────────────────────────────────────────
def setup_constraints():
    constraints = [
        "CREATE CONSTRAINT IF NOT EXISTS FOR (u:User)            REQUIRE u.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (f:Folder)          REQUIRE f.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (a:Asset)           REQUIRE a.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (v:AssetVersionLog) REQUIRE v.id IS UNIQUE",
    ]
    with driver.session() as session:
        for c in constraints:
            session.run(c)
