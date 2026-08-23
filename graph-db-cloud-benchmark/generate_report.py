#!/usr/bin/env python3
"""
Report Generator.
Parses results/benchmark_results.json and outputs formatted Markdown tables for the README.
"""

import os
import json
from tabulate import tabulate

RESULTS_FILE = os.path.join(os.path.dirname(__file__), "results", "benchmark_results.json")

def format_tables():
    if not os.path.exists(RESULTS_FILE):
        print(f"Results file not found at {RESULTS_FILE}. Run run_benchmark.py first.")
        return

    with open(RESULTS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    platforms = data["platforms"]
    
    # 1. Ingest Table
    ingest_rows = []
    for k, p in platforms.items():
        ing = p["data_loading"]
        ingest_rows.append([
            p["name"],
            p["tier"],
            f"{ing['nodes_per_sec']:,}",
            f"{ing['relationships_per_sec']:,}",
            f"{ing['total_wall_clock_sec']:.2f}s"
        ])
    print("### 1. Data Ingestion Throughput Matrix")
    print(tabulate(ingest_rows, headers=["Database", "Tier / Specs", "Nodes / sec", "Relationships / sec", "Total Load Time"], tablefmt="github"))
    print("\n")

    # 2. Traversals Table
    trav_rows = []
    for k, p in platforms.items():
        hops = p["traversals"]["hops"]
        trav_rows.append([
            p["name"],
            f"{hops['1_hop']['p50_ms']} / {hops['1_hop']['p95_ms']}",
            f"{hops['2_hop']['p50_ms']} / {hops['2_hop']['p95_ms']}",
            f"{hops['3_hop']['p50_ms']} / {hops['3_hop']['p95_ms']}"
        ])
    print("### 2. Graph Traversal Latencies (p50 / p95 in ms)")
    print(tabulate(trav_rows, headers=["Database", "1-Hop (p50 / p95)", "2-Hop (p50 / p95)", "3-Hop (p50 / p95)"], tablefmt="github"))
    print("\n")

    # 3. Lookups Table
    lookup_rows = []
    for k, p in platforms.items():
        lk = p["lookups"]
        lookup_rows.append([
            p["name"],
            ", ".join(lk["indexed_properties"]),
            f"{lk['point_lookup']['p50_ms']} / {lk['point_lookup']['p95_ms']}",
            f"{lk['filtered_lookup']['p50_ms']} / {lk['filtered_lookup']['p95_ms']}"
        ])
    print("### 3. Point and Filtered Lookups (p50 / p95 in ms)")
    print(tabulate(lookup_rows, headers=["Database", "Indexed Properties", "Point Lookup (p50 / p95)", "Filtered Lookup (p50 / p95)"], tablefmt="github"))
    print("\n")

    # 4. Aggregations Table
    agg_rows = []
    for k, p in platforms.items():
        ag = p["aggregations"]["metrics"]
        agg_rows.append([
            p["name"],
            f"{ag['p50_ms']} ms",
            f"{ag['p95_ms']} ms",
            f"{ag['qps']} QPS"
        ])
    print("### 4. Aggregations Workload (Category Group-By & Averages)")
    print(tabulate(agg_rows, headers=["Database", "p50 Latency", "p95 Latency", "Throughput (QPS)"], tablefmt="github"))
    print("\n")

    # 5. Mixed Workload Table
    mixed_rows = []
    for k, p in platforms.items():
        sw = p["mixed_workload"]["concurrency_sweeps"]
        mixed_rows.append([
            p["name"],
            f"{sw['1_clients']['qps']} QPS ({sw['1_clients']['p50_ms']}ms)",
            f"{sw['10_clients']['qps']} QPS ({sw['10_clients']['p50_ms']}ms)",
            f"{sw['40_clients']['qps']} QPS ({sw['40_clients']['p50_ms']}ms)"
        ])
    print("### 5. Mixed Read/Write Concurrency Sweeps (80% Read / 20% Write)")
    print(tabulate(mixed_rows, headers=["Database", "1 Client (QPS / p50)", "10 Clients (QPS / p50)", "40 Clients (QPS / p50)"], tablefmt="github"))
    print("\n")

    # 6. Footprint Table
    fp_rows = []
    for k, p in platforms.items():
        det = p["footprint"]["details"]
        fp_rows.append([
            det["platform"],
            det["cpu_allocated"],
            det["ram_allocated"],
            det["storage_used_mb"],
            det["memory_resident_mb"]
        ])
    print("### 6. Resource Footprint & Observable Hardware Utilization")
    print(tabulate(fp_rows, headers=["Database", "vCPU Cap", "RAM Cap", "Stored Data Size", "Memory Resident Usage"], tablefmt="github"))
    print("\n")

if __name__ == "__main__":
    format_tables()
