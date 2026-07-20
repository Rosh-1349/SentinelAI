"""
Cypher query library for the Cyber Digital Twin graph.
These mirror the NetworkX-based simulator (app/digital_twin/simulator.py)
but run natively inside Neo4j — useful to demonstrate graph-DB traversal
queries (variable-length paths, shortest path, centrality-style ranking)
for a NoSQL / graph database assignment.
"""
from typing import Dict, List
from app.graphdb.neo4j_client import run_query


def get_full_graph() -> Dict:
    nodes = run_query(
        "MATCH (a:Asset) RETURN a.asset_id AS id, a.name AS name, "
        "a.asset_type AS asset_type, a.zone AS zone, a.criticality AS criticality"
    )
    edges = run_query(
        "MATCH (a:Asset)-[:CONNECTS_TO]->(b:Asset) "
        "RETURN a.asset_id AS source, b.asset_id AS target"
    )
    return {"nodes": nodes, "edges": edges}


def blast_radius(entry_asset: str, max_hops: int = 4) -> Dict:
    """Variable-length path traversal from the entry asset, Neo4j-native."""
    rows = run_query(
        f"""
        MATCH (start:Asset {{asset_id: $entry}})
        MATCH path = (start)-[:CONNECTS_TO*1..{max_hops}]->(target:Asset)
        WITH target, min(length(path)) AS hops
        RETURN target.asset_id AS asset_id, target.name AS name,
               target.asset_type AS asset_type, target.zone AS zone,
               target.criticality AS criticality, hops
        ORDER BY target.criticality DESC, hops ASC
        """,
        {"entry": entry_asset},
    )
    total_criticality = sum(r["criticality"] or 0 for r in rows)
    blast_score = round(min(100, total_criticality * 12 + len(rows) * 3), 2)
    return {
        "entry_asset": entry_asset,
        "reachable_count": len(rows),
        "blast_radius_score": blast_score,
        "reachable_assets": rows,
    }


def shortest_attack_path(entry_asset: str, target_asset: str) -> Dict:
    rows = run_query(
        """
        MATCH (start:Asset {asset_id: $entry}), (end:Asset {asset_id: $target})
        MATCH path = shortestPath((start)-[:CONNECTS_TO*..10]->(end))
        RETURN [n IN nodes(path) | n.asset_id] AS path, length(path) AS hops
        """,
        {"entry": entry_asset, "target": target_asset},
    )
    if not rows:
        return {"error": "no path found"}
    return rows[0]


def most_critical_hubs(limit: int = 5) -> List[Dict]:
    """Ranks assets by in-degree (how many other assets can reach it) -
    a simple centrality proxy for identifying choke points / high-value nodes."""
    return run_query(
        """
        MATCH (a:Asset)<-[:CONNECTS_TO]-(other:Asset)
        RETURN a.asset_id AS asset_id, a.name AS name, a.criticality AS criticality,
               count(other) AS in_degree
        ORDER BY in_degree DESC, criticality DESC
        LIMIT $limit
        """,
        {"limit": limit},
    )