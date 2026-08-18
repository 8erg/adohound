import threading
import yaml
from concurrent.futures import ThreadPoolExecutor, as_completed

from dlt.sources.rest_api import RESTClient

from util import generate_node_id, decode_permissions
from manage_namespaces import get_security_namespace
from continuation_token_paginator import ContinuationTokenPaginator

from debugging import info_json,info

_thread_local = threading.local()

def _thread_client(ctx):
    if not hasattr(_thread_local, "client"):
        _thread_local.client = RESTClient(
            base_url=ctx.client.base_url,
            headers=dict(ctx.client.headers or {}),
            auth=ctx.client.auth,
        )
    return _thread_local.client


def _enrich(ctx, pipeline: dict):
    thread_ctx = type("_Ctx", (), {})()
    thread_ctx.org_name = ctx.org_name
    thread_ctx.client = _thread_client(ctx)
    fetch_yaml_config(thread_ctx, pipeline)

    return pipeline
    

def fetch_pipelines(ctx):
    futures = []
    nbr_pipelines = 0
    paginator = ContinuationTokenPaginator()
    
    for project in ctx.projects:
        try:
            with ThreadPoolExecutor(max_workers=10) as pool:
                for pipelines in ctx.client.paginate(
                    f"{ctx.org_name}/{project.get("id")}/_apis/build/definitions?includeAllProperties=true",
                    paginator=paginator
                ):
                    for pipeline in pipelines:
                        pipeline["node_id"] = generate_node_id(pipeline.get("id"), ctx.org_name + "PIPELINE")
                        pipeline["org_name"] = ctx.org_name

                        futures.append(pool.submit(_enrich,ctx,pipeline))

                for future in as_completed(futures):
                    try:
                        pipeline = future.result()
                        nbr_pipelines += 1
                        ctx.pipelines.append(pipeline)
                    except Exception as e:
                        info(f"fetch_pipeline_yaml_config enrich error: {e}")


        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                info(f"fetch_pipelines {ctx.org_name}/{project.get("id")}: HTTP {status}")
            info(e)

    return {"nbr_pipelines" : nbr_pipelines}

def fetch_yaml_config(ctx, pipeline: dict):
    try:
        config_json = ctx.client.post(
            f"/{ctx.org_name}/{pipeline.get("project").get("id")}/_apis/pipelines/{pipeline.get("id")}/preview?api-version=7.1",
            json={"previewRun": True},
            headers={"Content-Type": "application/json"}
            ).json()

        config_yaml = yaml.safe_load(config_json.get("finalYaml",""))
        
        if config_yaml:
            trigger_branch_name = config_yaml.get("trigger", {}).get("branches", {}).get("include", [])
            pipeline["trigger_branch_name"] = trigger_branch_name


    except Exception as e:
        response = getattr(e, "response", None)
        if response is not None:
            info(f"fetch_pipeline_build_definition {pipeline.get('id')}: HTTP {response.status_code}")
        info(e)


def convert_permissions(ctx, acl: dict, ns: dict, pipeline: dict):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.pipeline_permissions.setdefault(descriptor,{})[pipeline.get("node_id")] = {
            "effective_allows": effective_allows,
            "project_id" : pipeline.get("project").get("id")
        }


def fetch_pipeline_permissions(ctx):
    nbr_perm = 0
    ns = get_security_namespace(ctx,"Build")

    for pipeline in ctx.pipelines:
        try:
            for acls in ctx.client.paginate(
                f"{ctx.org_name}/_apis/accesscontrollists/{ns.get("namespaceId")}"
                f"?token={pipeline.get("project").get("id")}/{pipeline.get("id")}"
                f"&includeExtendedInfo=true"
            ):
                for acl in acls:
                    convert_permissions(ctx, acl,ns, pipeline)
                    nbr_perm += 1
        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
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
                response = getattr(e, "response", None)
                if response is not None:
                    status = response.status_code
                    info(f"fetch_pipeline_access_perm_on_variable_groups {ctx.org_name}/{var_group.get("id")}: HTTP {status}")
                info(e)

    return {"nbr_pipeline_permissions_on_var_group" : nbr_perm}

def fetch_pipeline_access_perm_on_sc(ctx):
    nbr_perm = 0

    for sc in ctx.scs:
        try:
            permissions = ctx.client.get(f"/{ctx.org_name}/{sc.get("project_id")}/_apis/pipelines/pipelinepermissions/endpoint/{sc.get("id")}").json().get("pipelines",[])
            
            for perm in permissions:
                if "authorized_pipelines" not in sc:
                    sc["authorized_pipelines"] = []
                sc["authorized_pipelines"].append(perm["id"])
                nbr_perm += 1

        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                info(f"fetch_pipeline_access_perm_on_sc {ctx.org_name}/{sc.get("id")}: HTTP {status}")
            info(e)

    return {"nbr_pipeline_permissions_on_sc" : nbr_perm}


def fetch_pipeline_access_perm_on_agent_pools(ctx):
    nbr_perm = 0

    for queue in ctx.queues:
        try:
            permissions = ctx.client.get(f"/{ctx.org_name}/{sc.get("project_id")}/_apis/pipelines/pipelinepermissions/queue/{queue.get("id")}").json().get("pipelines",[])
            
            for perm in permissions:
                info_json(perm)
                #if "authorized_pipelines" not in sc:
                #    sc["authorized_pipelines"] = []
                #sc["authorized_pipelines"].append(perm["id"])
                nbr_perm += 1

        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                info(f"fetch_pipeline_access_perm_on_ap {ctx.org_name}/{queue.get("id")}: HTTP {status}")
            info(e)

    return {"nbr_pipeline_permissions_on_sc" : nbr_perm}