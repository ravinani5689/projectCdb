"""
Workload 4: Aggregations Benchmark (Count, Group By, Avg over Labels & Relationships).
Measures p50 and p95 latency (ms).
"""

import time
from typing import Dict, Any
from src.drivers.base import BaseGraphClient
from src.metrics import LatencyCollector

def run_aggregations_benchmark(
    client: BaseGraphClient,
    warmup_runs: int = 15,
    iterations: int = 100
) -> Dict[str, Any]:
    print(f"[{client.name}] Starting Aggregations Benchmark...")
    
    # Aggregation query grouping by category and computing edge counts and average scores
    query = """
    MATCH (p:Paper)-[r:CITES]->()
    RETURN p.category AS category, count(r) AS total_citations, avg(p.citation_score) AS avg_citation_score
    ORDER BY total_citations DESC
    """
    
    collector = LatencyCollector("aggregation_group_by")
    
    # Warmup
    for _ in range(warmup_runs):
        try:
            client.execute_read_query(query)
        except Exception:
            pass
            
    # Measure
    collector.start()
    for _ in range(iterations):
        t0 = time.perf_counter()
        try:
            client.execute_read_query(query)
            lat = (time.perf_counter() - t0) * 1000.0
            collector.record(lat)
        except Exception:
            collector.record_error()
    collector.stop()
    
    summary = collector.get_summary()
    print(f"[{client.name}] Aggregations - p50: {summary['p50_ms']} ms | p95: {summary['p95_ms']} ms | QPS: {summary['qps']}")
    
    return {
        "workload": "aggregations",
        "query_type": "Group-by Category with citation count and avg score",
        "metrics": summary
    }
