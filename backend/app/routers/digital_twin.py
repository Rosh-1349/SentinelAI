"""
Cyber Digital Twin - API endpoints.
Exposes both the fast in-memory NetworkX simulation (attack paths, blast
radius, lateral movement) and the persistent Neo4j graph-database view.
"""
from fastapi import APIRouter, HTTPException
from typing import Optional

from app.schemas import DigitalTwinSimRequest
from app.digital_twin.simulator import simulate_attack_paths, lateral_movement_matrix
from app.digital_twin.network_graph import build_topology

router = APIRouter(prefix="/digital-twin", tags=["Cyber Digital Twin"])


@router.get("/topology")
def get_topology():
    G = build_topology()
    return {
        "nodes": [
            {"id": n, **{k: v for k, v in G.nodes[n].items() if k != "connects_to"}}
            for n in G.nodes
        ],
        "edges": [{"source": u, "target": v} for u, v in G.edges],
    }


@router.post("/simulate")
def simulate(req: DigitalTwinSimRequest):
    result = simulate_attack_paths(req.entry_asset, req.max_hops)
    if "error" in result:
        raise HTTPException(404, result["error"])
    return result


@router.get("/lateral-movement")
def lateral_movement():
    return {"matrix": lateral_movement_matrix()}


# ---- Neo4j-backed graph-database endpoints (NoSQL layer) ----

@router.post("/neo4j/sync")
def sync_neo4j():
    from app.graphdb.sync import sync_assets_to_neo4j
    try:
        return sync_assets_to_neo4j()
    except Exception as e:
        raise HTTPException(503, f"Neo4j unavailable: {e}")


@router.get("/neo4j/graph")
def neo4j_graph():
    from app.graphdb.queries import get_full_graph
    try:
        return get_full_graph()
    except Exception as e:
        raise HTTPException(503, f"Neo4j unavailable: {e}")


@router.get("/neo4j/blast-radius/{entry_asset}")
def neo4j_blast_radius(entry_asset: str, max_hops: int = 4):
    from app.graphdb.queries import blast_radius
    try:
        return blast_radius(entry_asset, max_hops)
    except Exception as e:
        raise HTTPException(503, f"Neo4j unavailable: {e}")


@router.get("/neo4j/path")
def neo4j_path(entry_asset: str, target_asset: str):
    from app.graphdb.queries import shortest_attack_path
    try:
        result = shortest_attack_path(entry_asset, target_asset)
        if "error" in result:
            raise HTTPException(404, result["error"])
        return result
    except Exception as e:
        raise HTTPException(503, f"Neo4j unavailable: {e}")


@router.get("/neo4j/critical-hubs")
def neo4j_critical_hubs(limit: int = 5):
    from app.graphdb.queries import most_critical_hubs
    try:
        return {"hubs": most_critical_hubs(limit)}
    except Exception as e:
        raise HTTPException(503, f"Neo4j unavailable: {e}")