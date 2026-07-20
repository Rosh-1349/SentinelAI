"""
Cyber Digital Twin - network topology model.
Builds a directed graph of assets and their reachability relationships,
mirroring a typical Purdue-model OT/IT network for critical infrastructure.
"""
import json
from pathlib import Path
import networkx as nx

ASSETS_PATH = Path(__file__).parent.parent / "data" / "sample_assets.json"


def load_assets():
    with open(ASSETS_PATH) as f:
        return json.load(f)


def build_topology() -> nx.DiGraph:
    """Builds the OT/IT network graph from sample assets + zone connectivity rules."""
    assets = load_assets()
    G = nx.DiGraph()

    for a in assets:
        G.add_node(a["asset_id"], **a)

    # connect assets based on declared "connects_to" edges in the dataset
    for a in assets:
        for target in a.get("connects_to", []):
            G.add_edge(a["asset_id"], target, weight=1)

    return G