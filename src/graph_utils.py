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

def load_graphs_by_group(graphs_dir):
    '''
    Load all subject graphs from edge list CSVs, split into 3 groups:
    Control, PD-MCI, PD-NC.

    Parameters
    ----------
    graphs_dir : str or Path
        Directory containing per-subject subdirectories and
        edge_list_summary_*.csv

    Returns
    -------
    dict : {'Control': [nx.Graph, ...], 'PD-MCI': [nx.Graph, ...], 'PD-NC': [nx.Graph, ...]}
    '''
    graphs_dir = Path(graphs_dir)

    # Find summary CSV
    summary_files = list(graphs_dir.glob('edge_list_summary_*.csv'))
    if not summary_files:
        raise FileNotFoundError(f'No edge_list_summary_*.csv found in {graphs_dir}')
    summary_df = pd.read_csv(summary_files[0])

    groups = {'Control': [], 'PD-MCI': [], 'PD-NC': []}

    for _, row in summary_df.iterrows():
        subject_id = row['subject_id']
        group = row['group']
        if group not in groups:
            continue

        subject_dir = graphs_dir / subject_id
        labeled_files = list(subject_dir.glob('edgelist_labeled_*.csv'))
        if not labeled_files:
            continue

        df = pd.read_csv(labeled_files[0])
        df = df[df['weight'] != 0]
        G = nx.from_pandas_edgelist(
            df, source='source', target='target',
            edge_attr='weight', create_using=nx.Graph
        )
        # Add node label attributes
        label_map = dict(zip(df['source'], df['source_label']))
        nx.set_node_attributes(G, label_map, name='label')
        # Remove background node 0 if present
        if 0 in G:
            G.remove_node(0)
        groups[group].append(G)

    for g, gs in groups.items():
        print(f'Loaded {len(gs):2d} graphs — {g}')
    return groups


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


def get_absval_subgraph(G):
    '''
    Return a copy where every edge weight is replaced by its absolute value.

    Retains anticorrelated edges (negative weights) but treats them as strong
    connections, allowing comparison with the positive-only variant.
    '''
    G_abs = G.copy()
    for u, v, d in G_abs.edges(data=True):
        d['weight'] = abs(d.get('weight', 0))
    return G_abs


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


def prepare_graph_for_paths_absval(G):
    '''
    Prepare graph for path-based measures using absolute-value weights:
    1. Replace all weights with |weight| (retains anticorrelated edges)
    2. Add distance = 1 - |weight|
    3. Return largest connected component

    Use alongside prepare_graph_for_paths for sensitivity analysis of
    the impact of discarding anticorrelations.
    '''
    G_abs = get_absval_subgraph(G)
    G_dist = add_distance_attribute(G_abs)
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
