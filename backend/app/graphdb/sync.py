"""
Syncs the OT/IT asset topology (from sample_assets.json) into Neo4j as a
property graph: (:Asset)-[:CONNECTS_TO]->(:Asset). This is what powers the
Digital Twin's persistent graph view and lets you run raw Cypher queries
for the NoSQL portion of the assignment.
"""
import json
from pathlib import Path
from app.graphdb.neo4j_client import run_query

ASSETS_PATH = Path(__file__).parent.parent / "data" / "sample_assets.json"


def load_assets():
    with open(ASSETS_PATH) as f:
        return json.load(f)


def clear_graph():
    run_query("MATCH (n) DETACH DELETE n")


def sync_assets_to_neo4j():
    """Wipes and rebuilds the asset graph in Neo4j from the sample dataset."""
    clear_graph()
    assets = load_assets()

    # create constraint for fast lookups (id required unique)
    run_query(
        "CREATE CONSTRAINT asset_id_unique IF NOT EXISTS "
        "FOR (a:Asset) REQUIRE a.asset_id IS UNIQUE"
    )

    for a in assets:
        run_query(
            """
            MERGE (a:Asset {asset_id: $asset_id})
            SET a.name = $name,
                a.asset_type = $asset_type,
                a.zone = $zone,
                a.criticality = $criticality,
                a.ip_address = $ip_address
            """,
            {
                "asset_id": a["asset_id"],
                "name": a.get("name", ""),
                "asset_type": a.get("asset_type", ""),
                "zone": a.get("zone", ""),
                "criticality": a.get("criticality", 0.5),
                "ip_address": a.get("ip_address", ""),
            },
        )

    for a in assets:
        for target in a.get("connects_to", []):
            run_query(
                """
                MATCH (src:Asset {asset_id: $src})
                MATCH (dst:Asset {asset_id: $dst})
                MERGE (src)-[:CONNECTS_TO]->(dst)
                """,
                {"src": a["asset_id"], "dst": target},
            )

    return {"assets_synced": len(assets)}