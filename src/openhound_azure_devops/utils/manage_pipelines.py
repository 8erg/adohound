import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from dlt.sources.rest_api import RESTClient

from util import generate_node_id, decode_permissions
from manage_namespaces import get_security_namespace
from continuation_token_paginator import ContinuationTokenPaginator

from debugging import info_json,info


def fetch_pipelines(ctx):
    nbr_pipelines = 0
    paginator = ContinuationTokenPaginator()
    
    for project in ctx.projects:
        try:
            for pipelines in ctx.client.paginate(
                f"{ctx.org_name}/{project["id"]}/_apis/build/definitions",
                paginator=paginator
            ):
                for pipeline in pipelines:
                    pipeline["node_id"] = generate_node_id(pipeline.get("id"), ctx.org_name + "PIPELINE")
                    pipeline["org_name"] = ctx.org_name
                    nbr_pipelines += 1
                    
                    ctx.pipelines.setdefault(project.get("id"), []).append(pipeline)
        except Exception as e:
            if e.response is not None:
                status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                info(f"fetch_pipelines {ctx.org_name}/{project.get("id")}: HTTP {status}")
            info(e)

    return {"nbr_pipelines" : nbr_pipelines}


def convert_permissions(ctx, acl: dict, ns: dict, pipeline_id: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.pipeline_permissions.setdefault(descriptor,{})[pipeline_id] = {
            "effective_allows": effective_allows
        }


def fetch_pipeline_permissions(ctx):
    nbr_perm = 0
    ns = get_security_namespace(ctx,"Build")

    for project_id,pipelines in ctx.pipelines.items():
        for pipeline in pipelines:
            try:
                for acls in ctx.client.paginate(
                    f"{ctx.org_name}/_apis/accesscontrollists/{ns.get("namespaceId")}"
                    f"?token={project_id}/{pipeline.get("id")}"
                    f"&includeExtendedInfo=true"
                ):
                    for acl in acls:
                        convert_permissions(ctx, acl,ns, pipeline["node_id"])
                        nbr_perm += 1
            except Exception as e:
                if e.response is not None:
                    status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                    info(f"fetch_pipeline_permissions {ctx.org_name}/{pipeline.get("name")}: HTTP {status}")
                info(e)

    return {"nbr_pipeline_permissions" : nbr_perm}


def fetch_pipeline_access_perm_on_variable_groups(ctx):
    nbr_perm = 0

    for var_group_list in ctx.var_groups.values():
        for var_group in var_group_list:
            try:
                permissions = ctx.client.get(f"/{ctx.org_name}/{var_group.get("project_id")}/_apis/pipelines/pipelinepermissions/variablegroup/{var_group.get("id")}").json().get("pipelines",[])
                
                for perm in permissions:
                    if "authorized_pipelines" not in var_group:
                        var_group["authorized_pipelines"] = []
                    var_group["authorized_pipelines"].append(perm["id"])
                    nbr_perm += 1
    
            except Exception as e:
                if e.response is not None:
                    status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                    info(f"fetch_pipeline_access_perm_on_variable_groups {ctx.org_name}/{var_group.get("id")}: HTTP {status}")
                info(e)

    return {"nbr_pipeline_permissions_on_var_group" : nbr_perm}

def fetch_pipeline_access_perm_on_sc(ctx):
    nbr_perm = 0

    for sc in ctx.scs:
        try:
            permissions = ctx.client.get(f"/{ctx.org_name}/{sc.get("project_id")}/_apis/pipelines/pipelinepermissions/endpoint/{sc.get("id")}").json().get("pipelines",[])
            
            for perm in permissions:
                info_json(perm)
                if "authorized_pipelines" not in sc:
                    sc["authorized_pipelines"] = []
                sc["authorized_pipelines"].append(perm["id"])
                nbr_perm += 1

        except Exception as e:
            if e.response is not None:
                status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                info(f"fetch_pipeline_access_perm_on_sc {ctx.org_name}/{sc.get("id")}: HTTP {status}")
            info(e)

    return {"nbr_pipeline_permissions_on_sc" : nbr_perm}
