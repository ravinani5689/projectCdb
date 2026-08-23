"""
Abstract base class for all Graph Database adapters.
Ensures uniform interface and fairness across all tested engines.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class BaseGraphClient(ABC):
    def __init__(self, name: str, uri: str, user: str = "", password: str = "", **kwargs):
        self.name = name
        self.uri = uri
        self.user = user
        self.password = password
        self.kwargs = kwargs

    @abstractmethod
    def connect(self):
        """Establish connection pool with database."""
        pass

    @abstractmethod
    def close(self):
        """Cleanly close database connections."""
        pass

    @abstractmethod
    def clear_database(self):
        """Drop existing nodes, edges, and schema for a clean benchmark start."""
        pass

    @abstractmethod
    def create_indexes(self):
        """Create indexes on Paper(id) and Paper(paper_id) to ensure fair lookups."""
        pass

    @abstractmethod
    def bulk_insert_nodes(self, nodes: List[Dict]) -> int:
        """Batch insert node entities."""
        pass

    @abstractmethod
    def bulk_insert_relationships(self, edges: List[Dict]) -> int:
        """Batch insert relationships between nodes."""
        pass

    @abstractmethod
    def execute_read_query(self, query: str, params: Optional[Dict] = None) -> List[Any]:
        """Execute a read-only query and return records."""
        pass

    @abstractmethod
    def execute_write_query(self, query: str, params: Optional[Dict] = None) -> Any:
        """Execute a write transaction."""
        pass

    @abstractmethod
    def get_storage_footprint(self) -> Dict[str, Any]:
        """Query platform for database storage size, memory usage, and instance specs."""
        pass
