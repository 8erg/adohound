import duckdb


def create_lookup_tables(con: duckdb.DuckDBPyConnection, schema: str = "_dlt_loads") -> None:
    con.execute(f"""
        CREATE OR REPLACE TABLE {schema}.node_ids AS
        SELECT id, id AS node_id FROM {schema}.users
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.groups
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.projects
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.pipelines
        UNION ALL
        SELECT id, id AS node_id FROM {schema}.agent_pools
    """)


def transforms(con: duckdb.DuckDBPyConnection, schema: str = "azure_devops") -> None:
    create_lookup_tables(con, schema)
