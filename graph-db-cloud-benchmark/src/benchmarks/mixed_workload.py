"""
Workload 5: Mixed Concurrent Read/Write Workload (Concurrency Sweeps: 1, 10, 40 clients, 80/20 mix).
Measures sustained QPS and latency under concurrent client load.
"""

import time
import random
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Any, List
from src.drivers.base import BaseGraphClient
from src.metrics import LatencyCollector

def worker_task(
    client: BaseGraphClient,
    node_ids: List[int],
    total_operations: int,
    read_ratio: float = 0.8
) -> List[float]:
    latencies = []
    read_query = "MATCH (p:Paper {id: $id})-[:CITES]->(t:Paper) RETURN count(t)"
    write_query = "MATCH (p:Paper {id: $id}) SET p.citation_score = p.citation_score + 1"
    
    for _ in range(total_operations):
        nid = random.choice(node_ids)
        is_read = random.random() < read_ratio
        t0 = time.perf_counter()
        try:
            if is_read:
                client.execute_read_query(read_query, {"id": nid})
            else:
                client.execute_write_query(write_query, {"id": nid})
            lat = (time.perf_counter() - t0) * 1000.0
            latencies.append(lat)
        except Exception:
            pass
    return latencies

def run_mixed_workload_benchmark(
    client: BaseGraphClient,
    node_ids: List[int],
    concurrency_levels: List[int] = [1, 10, 40],
    ops_per_client: int = 50
) -> Dict[str, Any]:
    print(f"[{client.name}] Starting Mixed Workload Benchmark (Concurrency Sweeps: {concurrency_levels}, 80/20 Read/Write)...")
    
    sweep_results = {}
    
    for concurrency in concurrency_levels:
        collector = LatencyCollector(f"mixed_{concurrency}_clients")
        collector.start()
        
        with ThreadPoolExecutor(max_workers=concurrency) as executor:
            futures = [
                executor.submit(worker_task, client, node_ids, ops_per_client, 0.8)
                for _ in range(concurrency)
            ]
            
            for f in as_completed(futures):
                latencies = f.result()
                for lat in latencies:
                    collector.record(lat)
                    
        collector.stop()
        summary = collector.get_summary()
        sweep_results[f"{concurrency}_clients"] = summary
        print(f"[{client.name}] Concurrency {concurrency} clients -> Sustained QPS: {summary['qps']} | p50: {summary['p50_ms']} ms | p95: {summary['p95_ms']} ms")
        
    return {
        "workload": "mixed_workload",
        "read_ratio": 0.80,
        "write_ratio": 0.20,
        "concurrency_sweeps": sweep_results
    }
