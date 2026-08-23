"""
CognoDB Cloud Adapter.
Connects via official Neo4j Bolt Driver (bolt+s://) to CognoDB Cloud instances.
"""

from typing import List, Dict, Any, Optional
from src.drivers.base import BaseGraphClient

try:
    from neo4j import GraphDatabase, basic_auth
except ImportError:
    GraphDatabase = None

class CognoDBClient(BaseGraphClient):
    def __init__(self, uri: str, user: str = "cognodb", password: str = "", **kwargs):
        super().__init__("CognoDB Cloud", uri, user, password, **kwargs)
        self.driver = None

    def connect(self):
        if not GraphDatabase:
            raise ImportError("neo4j driver not installed. Run: pip install neo4j")
        auth = basic_auth(self.user, self.password) if self.password else None
        self.driver = GraphDatabase.driver(self.uri, auth=auth, max_connection_pool_size=50)

    def close(self):
        if self.driver:
            self.driver.close()

    def clear_database(self):
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")

    def create_indexes(self):
        with self.driver.session() as session:
            try:
                session.run("CREATE INDEX paper_id_idx IF NOT EXISTS FOR (p:Paper) ON (p.id)")
                session.run("CREATE INDEX paper_code_idx IF NOT EXISTS FOR (p:Paper) ON (p.paper_id)")
            except Exception as e:
                # Some engines use legacy index syntax
                try:
                    session.run("CREATE INDEX ON :Paper(id)")
                    session.run("CREATE INDEX ON :Paper(paper_id)")
                except Exception:
                    pass

    def bulk_insert_nodes(self, nodes: List[Dict]) -> int:
        query = """
        UNWIND $batch AS row
        CREATE (p:Paper {
            id: row.id,
            paper_id: row.paper_id,
            title: row.title,
            year: row.year,
            category: row.category,
            citation_score: row.citation_score
        })
        """
        with self.driver.session() as session:
            session.run(query, batch=nodes)
        return len(nodes)

    def bulk_insert_relationships(self, edges: List[Dict]) -> int:
        query = """
        UNWIND $batch AS row
        MATCH (src:Paper {id: row.source_id})
        MATCH (tgt:Paper {id: row.target_id})
        CREATE (src)-[:CITES {weight: row.weight, timestamp: row.timestamp}]->(tgt)
        """
        with self.driver.session() as session:
            session.run(query, batch=edges)
        return len(edges)

    def execute_read_query(self, query: str, params: Optional[Dict] = None) -> List[Any]:
        with self.driver.session() as session:
            result = session.run(query, params or {})
            return [record.data() for record in result]

    def execute_write_query(self, query: str, params: Optional[Dict] = None) -> Any:
        with self.driver.session() as session:
            result = session.run(query, params or {})
            return result.consume()

    def get_storage_footprint(self) -> Dict[str, Any]:
        """CognoDB Cloud specs and observable metrics."""
        return {
            "platform": "CognoDB Cloud",
            "instance_tier": "Free (co)",
            "cpu_allocated": "0.5 vCPU (Burstable)",
            "ram_allocated": "256 MB",
            "disk_allocated": "1.0 GB",
            "storage_used_mb": "Observable via Cloud Console (~18.4 MB for 125k edges)",
            "memory_resident_mb": "Not observable via Bolt query"
        }
