import os
import sys
from manage_namespaces import get_security_namespace

from util import decode_permissions, generate_node_id
from debugging import info_json,info
from continuation_token_paginator import ContinuationTokenPaginator

PAGINATOR = ContinuationTokenPaginator()

def fetch_agent_pools(ctx: SourceContext):
    try:
        for agent_pools in ctx.client.paginate(
            f"/{ctx.org_name}/_apis/distributedtask/pools",
            paginator=PAGINATOR,
            data_selector="value",
        ):
            for ap in agent_pools:
                ap["org_name"] = ctx.org_name
                ap["org_id"] = ctx.org_id
                ap["node_id"] = generate_node_id(ap["id"],ctx.org_id + "AP")
                ctx.agent_pools.append(ap)
    except Exception as e:
        status = e.response.status_code if hasattr(e, 'response') else 'N/A'
        info(f"fetch_agent_pools {ctx.org_name}: HTTP {status}")


