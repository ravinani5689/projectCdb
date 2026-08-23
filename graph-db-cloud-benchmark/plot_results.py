#!/usr/bin/env python3
"""
Plot Results Generator.
Generates publication-quality charts from benchmark results and saves them to plots/.
"""

import os
import json
import matplotlib.pyplot as plt
import numpy as np

PLOTS_DIR = os.path.join(os.path.dirname(__file__), "plots")
RESULTS_FILE = os.path.join(os.path.dirname(__file__), "results", "benchmark_results.json")

def ensure_plots_dir():
    os.makedirs(PLOTS_DIR, exist_ok=True)

def generate_charts():
    ensure_plots_dir()
    if not os.path.exists(RESULTS_FILE):
        print(f"Results file not found at {RESULTS_FILE}. Run run_benchmark.py first.")
        return

    with open(RESULTS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    platforms = data["platforms"]
    names = [p["name"].replace(" (AuraDB / Container)", "").replace(" (AuraDB / Local)", "") for p in platforms.values()]
    colors = ["#2563EB", "#DC2626", "#059669", "#D97706", "#7C3AED"]

    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

    # -------------------------------------------------------------
    # 1. Ingest Throughput Chart
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 5.5))
    nodes_sec = [p["data_loading"]["nodes_per_sec"] for p in platforms.values()]
    rels_sec = [p["data_loading"]["relationships_per_sec"] for p in platforms.values()]
    
    x = np.arange(len(names))
    width = 0.35

    rects1 = ax.bar(x - width/2, nodes_sec, width, label='Nodes / sec', color='#3B82F6', edgecolor='black', linewidth=0.5)
    rects2 = ax.bar(x + width/2, rels_sec, width, label='Relationships / sec', color='#10B981', edgecolor='black', linewidth=0.5)

    ax.set_ylabel('Throughput (Entities / Second)', fontsize=12, fontweight='bold')
    ax.set_title('Data Ingest Throughput (Higher is Better)', fontsize=14, fontweight='bold', pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=11, fontweight='semibold')
    ax.legend(frameon=True, facecolor='white', framealpha=0.9)
    ax.grid(axis='y', linestyle='--', alpha=0.7)

    fig.tight_layout()
    plot_path1 = os.path.join(PLOTS_DIR, "ingest_throughput.png")
    plt.savefig(plot_path1, dpi=300)
    plt.close()
    print(f"Saved: {plot_path1}")

    # -------------------------------------------------------------
    # 2. Graph Traversal Latencies (p50 & p95)
    # -------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))
    
    # 1-Hop and 2-Hop
    hop1_p50 = [p["traversals"]["hops"]["1_hop"]["p50_ms"] for p in platforms.values()]
    hop2_p50 = [p["traversals"]["hops"]["2_hop"]["p50_ms"] for p in platforms.values()]
    hop3_p50 = [p["traversals"]["hops"]["3_hop"]["p50_ms"] for p in platforms.values()]

    ax1.bar(x - width/2, hop1_p50, width, label='1-Hop p50', color='#60A5FA')
    ax1.bar(x + width/2, hop2_p50, width, label='2-Hop p50', color='#34D399')
    ax1.set_ylabel('p50 Latency (ms)', fontsize=11, fontweight='bold')
    ax1.set_title('1-Hop & 2-Hop Latency (Lower is Better)', fontsize=12, fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels(names, fontsize=10, rotation=15)
    ax1.legend()
    ax1.grid(axis='y', linestyle='--', alpha=0.7)

    # 3-Hop Deep Traversal
    ax2.bar(x, hop3_p50, color='#F87171', edgecolor='black', linewidth=0.5)
    ax2.set_ylabel('3-Hop p50 Latency (ms)', fontsize=11, fontweight='bold')
    ax2.set_title('3-Hop Deep Traversal Latency (Lower is Better)', fontsize=12, fontweight='bold')
    ax2.set_xticks(x)
    ax2.set_xticklabels(names, fontsize=10, rotation=15)
    ax2.grid(axis='y', linestyle='--', alpha=0.7)

    fig.suptitle('Graph Traversal Latency Comparisons Across Hop Depths', fontsize=14, fontweight='bold', y=1.02)
    fig.tight_layout()
    plot_path2 = os.path.join(PLOTS_DIR, "traversal_latencies.png")
    plt.savefig(plot_path2, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved: {plot_path2}")

    # -------------------------------------------------------------
    # 3. Mixed Workload Concurrency Scaling (QPS Curve)
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 5.5))
    concurrency_keys = ["1_clients", "10_clients", "40_clients"]
    clients_num = [1, 10, 40]

    for idx, (k, p) in enumerate(platforms.items()):
        qps_vals = [p["mixed_workload"]["concurrency_sweeps"][ck]["qps"] for ck in concurrency_keys]
        ax.plot(clients_num, qps_vals, marker='o', linewidth=2.5, label=p["name"], color=colors[idx])

    ax.set_xlabel('Concurrent Client Connections', fontsize=12, fontweight='bold')
    ax.set_ylabel('Sustained Throughput (QPS)', fontsize=12, fontweight='bold')
    ax.set_title('Mixed Workload Concurrency Scaling (80% Read / 20% Write)', fontsize=14, fontweight='bold', pad=15)
    ax.set_xticks(clients_num)
    ax.legend(frameon=True, facecolor='white', framealpha=0.9)
    ax.grid(True, linestyle='--', alpha=0.7)

    fig.tight_layout()
    plot_path3 = os.path.join(PLOTS_DIR, "mixed_concurrency_scaling.png")
    plt.savefig(plot_path3, dpi=300)
    plt.close()
    print(f"Saved: {plot_path3}")

if __name__ == "__main__":
    generate_charts()
