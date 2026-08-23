"""
Driver registry factory.
"""

from typing import Dict, Type
from src.drivers.base import BaseGraphClient
from src.drivers.cognodb import CognoDBClient
from src.drivers.neo4j_adapter import Neo4jClient
from src.drivers.memgraph_adapter import MemgraphClient
from src.drivers.falkordb_adapter import FalkorDBClient
from src.drivers.arcadedb_adapter import ArcadeDBClient
from src.config import DatabaseConfig

CLIENT_REGISTRY: Dict[str, Type[BaseGraphClient]] = {
    "cognodb": CognoDBClient,
    "neo4j": Neo4jClient,
    "memgraph": MemgraphClient,
    "falkordb": FalkorDBClient,
    "arcadedb": ArcadeDBClient
}

def create_client(db_key: str, config: DatabaseConfig) -> BaseGraphClient:
    if db_key == "cognodb":
        return CognoDBClient(uri=config.uri, user=config.user, password=config.password)
    elif db_key == "neo4j":
        return Neo4jClient(uri=config.uri, user=config.user, password=config.password)
    elif db_key == "memgraph":
        return MemgraphClient(uri=config.uri, user=config.user, password=config.password)
    elif db_key == "falkordb":
        return FalkorDBClient(host=config.uri, port=config.extra_params.get("port", 6379), password=config.password)
    elif db_key == "arcadedb":
        return ArcadeDBClient(uri=config.uri, user=config.user, password=config.password)
    else:
        raise ValueError(f"Unknown database key: {db_key}")
