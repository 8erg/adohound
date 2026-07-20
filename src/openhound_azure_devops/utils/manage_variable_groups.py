from util import generate_node_id
from debugging import info_json,info
from continuation_token_paginator import ContinuationTokenPaginator


def fetch_variable_groups(ctx: SourceContext):
    paginator = ContinuationTokenPaginator()
    
    info("[+] Fetching variable groups...")
    
    for project in ctx.projects:
        try:
            project_id = project["id"]
            for var_groups in ctx.client.paginate(
                f"{ctx.org_name}/{project_id}/_apis/distributedtask/variablegroups",
                paginator=paginator
            ):
                for var_group in var_groups:
                    var_group["node_id"] = generate_node_id(var_group["id"],ctx.org_id + "VARIABLEGROUP")
                    var_group["org_name"] = ctx.org_name
                    var_group["org_id"] = ctx.org_id
                    ctx.var_groups.setdefault(project_id, []).append(var_group)
        except Exception as e:
            status = e.response.status_code if hasattr(e, 'response') else 'N/A'
            info(f"fetch_variable_groups {ctx.org_name}/{project_id}: HTTP {status}")
            info(e)
