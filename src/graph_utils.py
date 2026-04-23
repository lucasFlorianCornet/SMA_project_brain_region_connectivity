'''
Shared utilities for loading and preparing brain connectivity graphs.

Used by all exploration notebooks to ensure consistent graph handling
across analyses (weight transformations, positive-edge filtering, etc.).
'''

import networkx as nx
import numpy as np
import pandas as pd
from pathlib import Path


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------

def load_graphml_graphs(exported_dir):
    '''
    Load all GraphML graphs from the exported_graphs directory.

    Parameters
    ----------
    exported_dir : str or Path
        Directory containing graph_control_*.graphml and graph_parkinson_*.graphml

    Returns
    -------
    dict : {'control': [nx.Graph, ...], 'parkinson': [nx.Graph, ...]}
    '''
    exported_dir = Path(exported_dir)

    control_graphs = []
    for f in sorted(exported_dir.glob('graph_control_*.graphml'),
                    key=lambda p: int(p.stem.split('_')[-1])):
        G = nx.read_graphml(f)
        G = nx.relabel_nodes(G, {n: int(n) for n in G.nodes()})
        control_graphs.append(G)

    parkinson_graphs = []
    for f in sorted(exported_dir.glob('graph_parkinson_*.graphml'),
                    key=lambda p: int(p.stem.split('_')[-1])):
        G = nx.read_graphml(f)
        G = nx.relabel_nodes(G, {n: int(n) for n in G.nodes()})
        parkinson_graphs.append(G)

    print(f'Loaded {len(control_graphs)} control graphs, '
          f'{len(parkinson_graphs)} parkinson graphs')
    return {'control': control_graphs, 'parkinson': parkinson_graphs}


# ---------------------------------------------------------------------------
# Weight / distance helpers
# ---------------------------------------------------------------------------

def get_positive_subgraph(G):
    '''Return a copy keeping only positive-weight edges.'''
    pos_edges = [
        (u, v) for u, v, d in G.edges(data=True) if d.get('weight', 0) > 0
    ]
    return G.edge_subgraph(pos_edges).copy()


def add_distance_attribute(G):
    '''
    Add ``distance = 1 - weight`` to every edge (returns a copy).

    Maps correlation weights (higher = closer) to distances (lower = closer)
    required by Dijkstra-based shortest-path algorithms.
    '''
    G_dist = G.copy()
    for u, v, d in G_dist.edges(data=True):
        d['distance'] = 1.0 - d['weight']
    return G_dist


def get_largest_component(G):
    '''Return the largest connected component as a graph copy.'''
    if nx.is_connected(G):
        return G.copy()
    largest_cc = max(nx.connected_components(G), key=len)
    return G.subgraph(largest_cc).copy()


def prepare_graph_for_paths(G):
    '''
    Prepare graph for path-based measures:
    1. Keep only positive edges
    2. Add distance = 1 - weight
    3. Return largest connected component
    '''
    G_pos = get_positive_subgraph(G)
    G_dist = add_distance_attribute(G_pos)
    G_lcc = get_largest_component(G_dist)
    return G_lcc


# ---------------------------------------------------------------------------
# Yeo network helpers
# ---------------------------------------------------------------------------

YEO_NETWORKS = ['Vis', 'SomMot', 'DorsAttn', 'SalVentAttn',
                'Limbic', 'Cont', 'Default']


def get_network_rois(G, network_name):
    '''
    Get node IDs belonging to a specific Yeo 7-network.

    Parameters
    ----------
    network_name : str
        One of 'Vis', 'SomMot', 'DorsAttn', 'SalVentAttn',
        'Limbic', 'Cont', 'Default'
    '''
    labels = nx.get_node_attributes(G, 'label')
    return [node for node, label in labels.items()
            if network_name in str(label)]


def get_yeo_network_assignment(G):
    '''
    Return dict mapping each node to its Yeo 7-network name.
    Parses from label format: 7Networks_{hemisphere}_{network}_{index}
    '''
    labels = nx.get_node_attributes(G, 'label')
    assignment = {}
    for node, label in labels.items():
        parts = str(label).split('_')
        if len(parts) >= 3:
            assignment[node] = parts[2]
        else:
            assignment[node] = 'Unknown'
    return assignment
