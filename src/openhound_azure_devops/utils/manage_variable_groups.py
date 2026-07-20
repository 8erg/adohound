from util import generate_node_id,decode_permissions
from debugging import info_json,info
from manage_namespaces import get_security_namespace

from continuation_token_paginator import ContinuationTokenPaginator
import urllib.parse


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


def convert_permissions(ctx: SourceContext, acl: dict, ns: dict, vg_id: str, org_name: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        print(descriptor)
        info(effective_allows)
        ctx.vg_permissions.setdefault(descriptor,{})[vg_id] = {
            "effective_allows": effective_allows
        }


def fetch_vg_permissions(ctx: SourceContext):
    ns = get_security_namespace(ctx,"Library")

    info("[+] Fetching variable groups permissions...")

    for project_id,var_groups in ctx.var_groups.items():
        for vg in var_groups:
            org_name = vg["org_name"]
            try:
                for acls in ctx.client.paginate(
                    f"{org_name}/_apis/accesscontrollists/{ns["namespaceId"]}"
                    f"?token=Library/{project_id}/VariableGroup/{vg["id"]}"
                    f"&includeExtendedInfo=true"
                ):
                    for acl in acls:
                        convert_permissions(ctx, acl,ns, vg["node_id"], org_name)
            except Exception as e:
                status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                info(f"fetch_vg_permissions {org_name}/{vg['name']}: HTTP {status}")
                info(e)
