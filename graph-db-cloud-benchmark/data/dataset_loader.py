"""
Data loader helper for streaming batches of nodes and relationships into graph database drivers.
"""

import os
import csv
from typing import Iterator, List, Dict

PROCESSED_DATA_DIR = os.path.join(os.path.dirname(__file__), "processed")

def get_nodes_path() -> str:
    return os.path.join(PROCESSED_DATA_DIR, "nodes.csv")

def get_edges_path() -> str:
    return os.path.join(PROCESSED_DATA_DIR, "edges.csv")

def load_all_nodes() -> List[Dict]:
    nodes_file = get_nodes_path()
    if not os.path.exists(nodes_file):
        raise FileNotFoundError(f"Nodes file not found at {nodes_file}. Run data/download_dataset.py first.")
    
    nodes = []
    with open(nodes_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            nodes.append({
                "id": int(row["id"]),
                "paper_id": row["paper_id"],
                "title": row["title"],
                "year": int(row["year"]),
                "category": row["category"],
                "citation_score": int(row["citation_score"])
            })
    return nodes

def load_all_edges() -> List[Dict]:
    edges_file = get_edges_path()
    if not os.path.exists(edges_file):
        raise FileNotFoundError(f"Edges file not found at {edges_file}. Run data/download_dataset.py first.")
    
    edges = []
    with open(edges_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            edges.append({
                "source_id": int(row["source_id"]),
                "target_id": int(row["target_id"]),
                "rel_type": row["rel_type"],
                "weight": float(row["weight"]),
                "timestamp": row["timestamp"]
            })
    return edges

def batch_iterator(items: List, batch_size: int = 1000) -> Iterator[List]:
    for i in range(0, len(items), batch_size):
        yield items[i:i + batch_size]
