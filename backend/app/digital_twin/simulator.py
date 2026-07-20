"""
Cyber Digital Twin - Attack Simulation Engine.
Simulates lateral movement, computes likely attack paths towards
critical/high-value assets, and estimates blast radius if a given
entry asset is compromised.
"""
from typing import Dict, List
import networkx as nx
from app.digital_twin.network_graph import build_topology


def simulate_attack_paths(entry_asset: str, max_hops: int = 4) -> Dict:
    G = build_topology()
    if entry_asset not in G:
        return {"error": f"asset '{entry_asset}' not found in topology"}

    # blast radius = every node reachable within max_hops from entry_asset
    lengths = nx.single_source_shortest_path_length(G, entry_asset, cutoff=max_hops)
    reachable = [n for n in lengths if n != entry_asset]

    # rank critical targets by criticality * inverse distance
    targets = []
    for node in reachable:
        data = G.nodes[node]
        dist = lengths[node]
        criticality = data.get("criticality", 0.3)
        score = criticality / dist
        targets.append({
            "asset_id": node,
            "name": data.get("name", node),
            "asset_type": data.get("asset_type", "unknown"),
            "zone": data.get("zone", "unknown"),
            "criticality": criticality,
            "hops": dist,
            "path_score": round(score, 3),
        })
    targets.sort(key=lambda x: x["path_score"], reverse=True)

    # concrete attack paths to the top 3 highest-value targets
    attack_paths = []
    for t in targets[:3]:
        try:
            path = nx.shortest_path(G, entry_asset, t["asset_id"])
            attack_paths.append({
                "target": t["asset_id"],
                "target_name": t["name"],
                "path": path,
                "hops": len(path) - 1,
                "criticality": t["criticality"],
            })
        except nx.NetworkXNoPath:
            continue

    total_criticality = sum(G.nodes[n].get("criticality", 0.3) for n in reachable)
    blast_radius_score = round(min(100, total_criticality * 12 + len(reachable) * 3), 2)

    return {
        "entry_asset": entry_asset,
        "reachable_assets": reachable,
        "reachable_count": len(reachable),
        "blast_radius_score": blast_radius_score,
        "ranked_targets": targets,
        "attack_paths": attack_paths,
        "graph_nodes": [
            {"id": n, **{k: v for k, v in G.nodes[n].items() if k != "connects_to"}}
            for n in G.nodes
        ],
        "graph_edges": [{"source": u, "target": v} for u, v in G.edges],
    }


def lateral_movement_matrix() -> List[Dict]:
    """For every asset, compute what it can reach - used for the attack-graph view."""
    G = build_topology()
    matrix = []
    for node in G.nodes:
        lengths = nx.single_source_shortest_path_length(G, node, cutoff=3)
        matrix.append({
            "asset_id": node,
            "reachable_within_3_hops": [n for n in lengths if n != node],
        })
    return matrix