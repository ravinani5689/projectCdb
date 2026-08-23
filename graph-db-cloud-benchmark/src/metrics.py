"""
Metrics collector and statistical calculations (p50, p90, p95, p99, throughput).
"""

import time
from typing import List, Dict, Any
import numpy as np

class LatencyCollector:
    def __init__(self, name: str):
        self.name = name
        self.latencies: List[float] = [] # milliseconds
        self.errors: int = 0
        self.start_wall_clock: float = 0.0
        self.end_wall_clock: float = 0.0

    def start(self):
        self.start_wall_clock = time.perf_counter()

    def stop(self):
        self.end_wall_clock = time.perf_counter()

    def record(self, latency_ms: float):
        self.latencies.append(latency_ms)

    def record_error(self):
        self.errors += 1

    def get_summary(self) -> Dict[str, Any]:
        if not self.latencies:
            return {
                "name": self.name,
                "count": 0,
                "p50_ms": None,
                "p90_ms": None,
                "p95_ms": None,
                "p99_ms": None,
                "avg_ms": None,
                "min_ms": None,
                "max_ms": None,
                "errors": self.errors,
                "total_time_sec": round(self.end_wall_clock - self.start_wall_clock, 3)
            }
        
        arr = np.array(self.latencies)
        total_time = self.end_wall_clock - self.start_wall_clock if self.end_wall_clock > self.start_wall_clock else np.sum(arr) / 1000.0
        qps = len(self.latencies) / total_time if total_time > 0 else 0.0

        return {
            "name": self.name,
            "count": len(self.latencies),
            "p50_ms": round(float(np.percentile(arr, 50)), 2),
            "p90_ms": round(float(np.percentile(arr, 90)), 2),
            "p95_ms": round(float(np.percentile(arr, 95)), 2),
            "p99_ms": round(float(np.percentile(arr, 99)), 2),
            "avg_ms": round(float(np.mean(arr)), 2),
            "min_ms": round(float(np.min(arr)), 2),
            "max_ms": round(float(np.max(arr)), 2),
            "std_ms": round(float(np.std(arr)), 2),
            "qps": round(float(qps), 2),
            "errors": self.errors,
            "total_time_sec": round(total_time, 3)
        }
