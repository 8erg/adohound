import os
import sys
from debugging import info_json,info
from util import generate_node_id


def fetch_service_connections(ctx: SourceContext):
    for project in ctx.projects:
        for service_connections in ctx.client.paginate(
            f"/{ctx.org_name}/{project["id"]}/_apis/serviceendpoint/endpoints"
        ):
            for sc in service_connections:
                sc["org_name"] = ctx.org_name
                sc["org_id"] = ctx.org_id
                sc["node_id"] = generate_node_id(sc["id"], ctx.org_id + "SC")

                ctx.scs.append(sc)