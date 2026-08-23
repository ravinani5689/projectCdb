"""
Workload 1: Data Ingestion Benchmark.
Measures Nodes/sec, Relationships/sec, and Total Wall-Clock Load Time.
"""

import time
from typing import Dict, Any, List
from src.drivers.base import BaseGraphClient
from data.dataset_loader import load_all_nodes, load_all_edges, batch_iterator

def run_ingest_benchmark(client: BaseGraphClient, batch_size: int = 1000) -> Dict[str, Any]:
    print(f"[{client.name}] Starting Data Ingest Benchmark...")
    
    # 1. Reset state
    client.clear_database()
    client.create_indexes()
    
    nodes = load_all_nodes()
    edges = load_all_edges()
    
    total_nodes = len(nodes)
    total_edges = len(edges)
    
    # 2. Ingest Nodes
    start_nodes_time = time.perf_counter()
    nodes_inserted = 0
    for batch in batch_iterator(nodes, batch_size=batch_size):
        nodes_inserted += client.bulk_insert_nodes(batch)
    end_nodes_time = time.perf_counter()
    
    nodes_duration_sec = end_nodes_time - start_nodes_time
    nodes_per_sec = nodes_inserted / nodes_duration_sec if nodes_duration_sec > 0 else 0
    
    # 3. Ingest Relationships
    start_edges_time = time.perf_counter()
    edges_inserted = 0
    for batch in batch_iterator(edges, batch_size=batch_size):
        edges_inserted += client.bulk_insert_relationships(batch)
    end_edges_time = time.perf_counter()
    
    edges_duration_sec = end_edges_time - start_edges_time
    edges_per_sec = edges_inserted / edges_duration_sec if edges_duration_sec > 0 else 0
    
    total_wall_clock_sec = nodes_duration_sec + edges_duration_sec
    
    print(f"[{client.name}] Ingest Finished: {nodes_inserted} nodes in {nodes_duration_sec:.2f}s ({nodes_per_sec:.1f} nodes/s), {edges_inserted} rels in {edges_duration_sec:.2f}s ({edges_per_sec:.1f} rels/s). Total: {total_wall_clock_sec:.2f}s.")
    
    return {
        "workload": "data_loading",
        "total_nodes": nodes_inserted,
        "nodes_per_sec": round(nodes_per_sec, 2),
        "nodes_duration_sec": round(nodes_duration_sec, 3),
        "total_relationships": edges_inserted,
        "relationships_per_sec": round(edges_per_sec, 2),
        "edges_duration_sec": round(edges_duration_sec, 3),
        "total_wall_clock_sec": round(total_wall_clock_sec, 3)
    }
