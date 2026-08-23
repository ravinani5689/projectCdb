"""
Workload 6: Observable Resource Footprint and Instance Specifications.
"""

from typing import Dict, Any
from src.drivers.base import BaseGraphClient

def run_footprint_benchmark(client: BaseGraphClient) -> Dict[str, Any]:
    print(f"[{client.name}] Collecting Observable Resource Footprint...")
    footprint = client.get_storage_footprint()
    return {
        "workload": "footprint",
        "details": footprint
    }
