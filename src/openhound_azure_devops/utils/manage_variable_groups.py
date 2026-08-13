import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from dlt.sources.rest_api import RESTClient

from util import generate_node_id,decode_permissions
from debugging import info_json,info,spinner
from manage_namespaces import get_security_namespace

from continuation_token_paginator import ContinuationTokenPaginator
import urllib.parse


def fetch_variable_groups(ctx):
    nbr_var_group = 0
    paginator = ContinuationTokenPaginator()
    
    for project in ctx.projects:
        try:
            project_id = project.get("id")
            
            for var_groups in ctx.client.paginate(
                f"{ctx.org_name}/{project_id}/_apis/distributedtask/variablegroups",
                paginator=paginator
            ):
                for var_group in var_groups:
                    var_group["node_id"] = generate_node_id(var_group.get("id"),ctx.org_name + "VARIABLEGROUP")
                    var_group["org_name"] = ctx.org_name
                    var_group["project_id"] = project_id
                    nbr_var_group += 1
                    
                    ctx.var_groups.setdefault(project_id, []).append(var_group)
        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                info(f"fetch_variable_groups {ctx.org_name}/{project_id}: HTTP {status}")
            info(e)

    return {"nbr_var_group" : nbr_var_group}


def convert_permissions(ctx, acl: dict, ns: dict, vg: dict):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        info(effective_allows)
        ctx.vg_permissions.setdefault(descriptor,{})[vg.get("node_id")] = {
            "effective_allows": effective_allows,
            "project_id": vg.get("project_id")
        }


def fetch_vg_permissions(ctx):
    nbr_perm = 0
    ns = get_security_namespace(ctx,"Library")

    for project_id,var_groups in ctx.var_groups.items():
        for vg in var_groups:
            try:
                for acls in ctx.client.paginate(
                    f"{ctx.org_name}/_apis/accesscontrollists/{ns.get("namespaceId")}"
                    f"?token=Library/{project_id}/VariableGroup/{vg.get("id")}"
                    f"&includeExtendedInfo=true"
                ):
                    for acl in acls:
                        convert_permissions(ctx, acl,ns, vg)
                        nbr_perm += 1
            except Exception as e:
                response = getattr(e, "response", None)
                if response is not None:
                    status = response.status_code
                    info(f"fetch_vg_permissions {ctx.org_name}/{vg['name']}: HTTP {status}")
                info(e)

    return {"nbr_vg_permissions" : nbr_perm}