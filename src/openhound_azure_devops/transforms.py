import duckdb


def create_lookup_tables(con: duckdb.DuckDBPyConnection, schema: str = "azure_devops") -> None:
    con.execute(f"""
        CREATE OR REPLACE TABLE {schema}.node_ids AS
        SELECT id, id AS node_id FROM {schema}.organizations
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.users
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.service_principals
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.groups
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.projects
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.agent_pools
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.agent_queues
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.agents
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.pipelines
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.repos
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.branches
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.branch_policies
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.variable_groups
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.feeds
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.artifacts
    """)


def transforms(con: duckdb.DuckDBPyConnection, schema: str = "azure_devops") -> None:
    create_lookup_tables(con, schema)
