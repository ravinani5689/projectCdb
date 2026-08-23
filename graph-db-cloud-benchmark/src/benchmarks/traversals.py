"""
Workload 2: Graph Traversals Benchmark (1-hop, 2-hop, 3-hop).
Measures p50 and p95 latency (ms) across randomly sampled start nodes.
"""

import time
import random
from typing import Dict, Any, List
from src.drivers.base import BaseGraphClient
from src.metrics import LatencyCollector

def run_traversals_benchmark(
    client: BaseGraphClient,
    node_ids: List[int],
    warmup_runs: int = 20,
    iterations: int = 100
) -> Dict[str, Any]:
    print(f"[{client.name}] Starting Graph Traversals Benchmark (1-hop, 2-hop, 3-hop)...")
    
    queries = {
        "1_hop": "MATCH (p:Paper {id: $id})-[:CITES]->(t:Paper) RETURN count(t) AS count",
        "2_hop": "MATCH (p:Paper {id: $id})-[:CITES*2]->(t:Paper) RETURN count(DISTINCT t) AS count",
        "3_hop": "MATCH (p:Paper {id: $id})-[:CITES*3]->(t:Paper) RETURN count(DISTINCT t) AS count"
    }
    
    results = {}
    sampled_nodes = random.sample(node_ids, min(iterations + warmup_runs, len(node_ids)))
    
    for hop_name, cypher_query in queries.items():
        collector = LatencyCollector(f"traversal_{hop_name}")
        
        # Warm-up phase
        for i in range(warmup_runs):
            nid = sampled_nodes[i % len(sampled_nodes)]
            try:
                client.execute_read_query(cypher_query, {"id": nid})
            except Exception:
                pass
                
        # Measurement phase
        collector.start()
        for i in range(warmup_runs, warmup_runs + iterations):
            nid = sampled_nodes[i % len(sampled_nodes)]
            t0 = time.perf_counter()
            try:
                client.execute_read_query(cypher_query, {"id": nid})
                lat = (time.perf_counter() - t0) * 1000.0
                collector.record(lat)
            except Exception as e:
                collector.record_error()
        collector.stop()
        
        results[hop_name] = collector.get_summary()
        print(f"[{client.name}] {hop_name.upper()} - p50: {results[hop_name]['p50_ms']} ms | p95: {results[hop_name]['p95_ms']} ms | QPS: {results[hop_name]['qps']}")
        
    return {
        "workload": "traversals",
        "hops": results
    }
