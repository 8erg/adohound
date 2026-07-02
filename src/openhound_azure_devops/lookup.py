from functools import lru_cache

from duckdb import DuckDBPyConnection
from openhound.core.lookup import LookupManager


class ADOLookup(LookupManager):
    def __init__(self, client: DuckDBPyConnection, schema: str = "azure_devops"):
        super().__init__(client, schema)
        self.schema = schema
        self.client = client

    @lru_cache
    def org_node_id(self) -> str | None:
        res = self._find_single_object(
            f"SELECT node_id FROM {self.schema}.node_ids LIMIT 1"
        )
        return res

    @lru_cache
    def node_id_for(self, entity_id: str) -> str | None:
        return self._find_single_object(
            f"SELECT node_id FROM {self.schema}.node_ids WHERE id = ?",
            [entity_id],
        )

    @lru_cache
    def get_pipelines_by_name(self, name: str) -> str | None:
        return self._find_single_object(
            f"SELECT id FROM {self.schema}.pipelines WHERE name = ?",
            [name],
        )

    @lru_cache
    def get_agent_pool_by_name(self, name: str) -> str | None:
        return self._find_single_object(
            f"SELECT id FROM {self.schema}.agent_pools WHERE name = ?",
            [name],
        )
