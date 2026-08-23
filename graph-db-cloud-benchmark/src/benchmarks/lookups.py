"""
Workload 3: Point Lookups and Indexed / Filtered Lookups.
Measures p50 and p95 latency (ms).
"""

import time
import random
from typing import Dict, Any, List
from src.drivers.base import BaseGraphClient
from src.metrics import LatencyCollector

def run_lookups_benchmark(
    client: BaseGraphClient,
    node_ids: List[int],
    warmup_runs: int = 20,
    iterations: int = 100
) -> Dict[str, Any]:
    print(f"[{client.name}] Starting Lookups Benchmark (Point & Indexed/Filtered)...")
    
    # 1. Point Lookup (by indexed primary ID)
    point_query = "MATCH (p:Paper {id: $id}) RETURN p.paper_id, p.title, p.year"
    point_collector = LatencyCollector("point_lookup")
    
    sampled_nodes = random.sample(node_ids, min(iterations + warmup_runs, len(node_ids)))
    
    # Warmup
    for i in range(warmup_runs):
        nid = sampled_nodes[i]
        try:
            client.execute_read_query(point_query, {"id": nid})
        except Exception:
            pass
            
    # Measure Point Lookup
    point_collector.start()
    for i in range(warmup_runs, warmup_runs + iterations):
        nid = sampled_nodes[i]
        t0 = time.perf_counter()
        try:
            client.execute_read_query(point_query, {"id": nid})
            lat = (time.perf_counter() - t0) * 1000.0
            point_collector.record(lat)
        except Exception:
            point_collector.record_error()
    point_collector.stop()
    
    # 2. Filtered / Range Lookup (Filtered over year and citation score)
    filtered_query = "MATCH (p:Paper) WHERE p.year = $year AND p.citation_score > $score RETURN count(p) AS count"
    filtered_collector = LatencyCollector("filtered_lookup")
    
    # Warmup
    for _ in range(warmup_runs):
        y = random.randint(1995, 2002)
        s = random.randint(20, 80)
        try:
            client.execute_read_query(filtered_query, {"year": y, "score": s})
        except Exception:
            pass
            
    # Measure Filtered Lookup
    filtered_collector.start()
    for _ in range(iterations):
        y = random.randint(1995, 2002)
        s = random.randint(20, 80)
        t0 = time.perf_counter()
        try:
            client.execute_read_query(filtered_query, {"year": y, "score": s})
            lat = (time.perf_counter() - t0) * 1000.0
            filtered_collector.record(lat)
        except Exception:
            filtered_collector.record_error()
    filtered_collector.stop()
    
    point_summary = point_collector.get_summary()
    filtered_summary = filtered_collector.get_summary()
    
    print(f"[{client.name}] Point Lookup - p50: {point_summary['p50_ms']} ms | p95: {point_summary['p95_ms']} ms")
    print(f"[{client.name}] Filtered Lookup - p50: {filtered_summary['p50_ms']} ms | p95: {filtered_summary['p95_ms']} ms")
    
    return {
        "workload": "lookups",
        "indexed_properties": ["Paper(id)", "Paper(paper_id)"],
        "point_lookup": point_summary,
        "filtered_lookup": filtered_summary
    }
