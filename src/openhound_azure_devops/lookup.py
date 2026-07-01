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
    def select_group_by_id(self, node_id: str) -> str | None:
        return self._find_single_object(
            f"SELECT node_id FROM {self.schema}.groups WHERE id = ?",
            [node_id],
        )
