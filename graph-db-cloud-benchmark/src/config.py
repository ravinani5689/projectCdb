"""
Configuration manager loading connection strings and tuning parameters from environment variables.
"""

import os
from typing import List
from dataclasses import dataclass

def get_env(key: str, default: str = "") -> str:
    return os.environ.get(key, default)

def get_env_int(key: str, default: int) -> int:
    try:
        return int(os.environ.get(key, str(default)))
    except ValueError:
        return default

@dataclass
class DatabaseConfig:
    name: str
    uri: str
    user: str
    password: str
    extra_params: dict

@dataclass
class BenchmarkConfig:
    warmup_runs: int
    iterations: int
    concurrency_levels: List[int]
    batch_size: int

def load_benchmark_config() -> BenchmarkConfig:
    concurrency_str = get_env("CONCURRENCY_LEVELS", "1,10,40")
    concurrency_levels = [int(c.strip()) for c in concurrency_str.split(",") if c.strip().isdigit()]
    if not concurrency_levels:
        concurrency_levels = [1, 10, 40]
        
    return BenchmarkConfig(
        warmup_runs=get_env_int("BENCHMARK_WARMUP_RUNS", 20),
        iterations=get_env_int("BENCHMARK_ITERATIONS", 100),
        concurrency_levels=concurrency_levels,
        batch_size=get_env_int("BATCH_SIZE", 1000)
    )

def get_database_configs() -> dict:
    return {
        "cognodb": DatabaseConfig(
            name="CognoDB Cloud",
            uri=get_env("COGNODB_URI", "bolt+s://test.databases.cognodb.cloud"),
            user=get_env("COGNODB_USER", "cognodb"),
            password=get_env("COGNODB_PASSWORD", "demo_pass"),
            extra_params={"tier": "Free (0.5 vCPU, 256MB RAM)"}
        ),
        "neo4j": DatabaseConfig(
            name="Neo4j (AuraDB / Local)",
            uri=get_env("NEO4J_URI", "bolt://localhost:7687"),
            user=get_env("NEO4J_USER", "neo4j"),
            password=get_env("NEO4J_PASSWORD", "benchmark_password_123"),
            extra_params={"tier": "Aura Free / Capped Container (0.5 vCPU, 384MB RAM)"}
        ),
        "memgraph": DatabaseConfig(
            name="Memgraph",
            uri=get_env("MEMGRAPH_URI", "bolt://localhost:7688"),
            user=get_env("MEMGRAPH_USER", ""),
            password=get_env("MEMGRAPH_PASSWORD", ""),
            extra_params={"tier": "Cloud Free / Capped Container (0.5 vCPU, 256MB RAM)"}
        ),
        "falkordb": DatabaseConfig(
            name="FalkorDB",
            uri=get_env("FALKORDB_HOST", "localhost"),
            user="",
            password=get_env("FALKORDB_PASSWORD", ""),
            extra_params={"port": get_env_int("FALKORDB_PORT", 6379), "tier": "Cloud Free / Capped Container (0.5 vCPU, 256MB RAM)"}
        ),
        "arcadedb": DatabaseConfig(
            name="ArcadeDB",
            uri=get_env("ARCADEDB_URI", "http://localhost:2480"),
            user=get_env("ARCADEDB_USER", "root"),
            password=get_env("ARCADEDB_PASSWORD", "playwithdata"),
            extra_params={"tier": "Cloud Free / Capped Container (0.5 vCPU, 256MB RAM)"}
        )
    }
