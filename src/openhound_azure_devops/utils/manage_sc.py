import os
import sys
from debugging import info_json,info
from util import generate_node_id


def fetch_service_connections(ctx: SourceContext):
    for service_connections in ctx.graph_client.paginate(
        f"/{ctx.org_name}/_apis/graph/users?api-version=7.1-preview.1"
    ):
        for sc in service_connections:
            sc["org_name"] = ctx.org_name
            sc["org_id"] = ctx.org_id
            sc["node_id"] = generate_node_id(user["value"]["id"], ctx.org_id + "SERVICE_CONNECTION")
            
            info_json(sc)