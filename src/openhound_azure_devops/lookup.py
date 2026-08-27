from functools import lru_cache

from duckdb import DuckDBPyConnection
from openhound.core.lookup import LookupManager


class ADOLookup(LookupManager):
    def __init__(self, client: DuckDBPyConnection, schema: str = "azure_devops"):
        super().__init__(client, schema)
        self.schema = schema
        self.client = client

    @lru_cache
    def find_project_by_project_id(self, project_id:str) -> str | None:
        return self._find_single_object(
            f"SELECT id FROM {self.schema}.projects WHERE project_id = ?",
            [project_id]
        )

    @lru_cache
    def find_repo_by_repo_id(self, repo_id:str) -> str | None:
        return self._find_single_object(
            f"SELECT id FROM {self.schema}.repos WHERE repo_id = ?",
            [repo_id]
        )

    @lru_cache
    def find_ap_by_ap_id(self, ap_id:str) -> str | None:
        return self._find_single_object(
            f"SELECT id FROM {self.schema}.agent_pools WHERE ap_id = ?",
            [ap_id]
        )

    @lru_cache
    def find_ap_by_name(self, name:str) -> str | None:
        return self._find_single_object(
            f"SELECT id FROM {self.schema}.agent_pools WHERE name = ?",
            [name]
        )

    @lru_cache
    def find_branch_by_repo_id_and_name(self, repo_id:str,name:str) -> str | None:
        return self._find_single_object(
            f"SELECT id FROM {self.schema}.branches WHERE repo_id = ? AND name = ?",
            [repo_id,name]
        )

    @lru_cache
    def find_pipeline_by_pipeline_id(self, pipeline_id:str) -> str | None:
        return self._find_single_object(
            f"SELECT id FROM {self.schema}.pipelines WHERE pipeline_id = ?",
            [pipeline_id]
        )

    @lru_cache
    def find_pipeline_by_pipeline_id(self, pipeline_id:str) -> str | None:
        return self._find_single_object(
            f"SELECT id FROM {self.schema}.pipelines WHERE pipeline_id = ?",
            [pipeline_id]
        )

    @lru_cache
    def node_id_for(self, entity_id: str) -> str | None:
        return self._find_single_object(
            f"SELECT node_id FROM {self.schema}.node_ids WHERE id = ?",
            [entity_id],
        )

    @lru_cache
    def find_feed_by_feed_id(self, feed_id: str) -> str | None:
        return self._find_single_object(
            f"SELECT id FROM {self.schema}.feeds WHERE feed_id = ?",
            [feed_id],
        )

