import os
import sys
from manage_namespaces import get_security_namespace

from util import decode_permissions, generate_node_id
from debugging import info_json,info
from continuation_token_paginator import ContinuationTokenPaginator


def fetch_agent_pools(ctx):
    paginator = ContinuationTokenPaginator()
    
    info("[+] Fetching agent pools...")

    try:
        for agent_pools in ctx.client.paginate(
            f"/{ctx.org_name}/_apis/distributedtask/pools",
            paginator=paginator
        ):
            for ap in agent_pools:
                ap["org_name"] = ctx.org_name
                ap["node_id"] = generate_node_id(ap.get("id"),ctx.org_name + "AP")
                ctx.agent_pools.append(ap)
    except Exception as e:
        if e != None:
            status = e.response.status_code if hasattr(e, 'response') else 'N/A'
            info(f"fetch_agent_pools {ctx.org_name}: HTTP {status}")
        info(e)


