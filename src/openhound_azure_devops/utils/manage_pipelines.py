import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from dlt.sources.rest_api import RESTClient

from util import generate_node_id, decode_permissions
from manage_namespaces import get_security_namespace
from continuation_token_paginator import ContinuationTokenPaginator

from debugging import info_json,info


def fetch_pipelines(ctx):
    paginator = ContinuationTokenPaginator()
    
    info("[+] Fetching pipelines...")
    
    for project in ctx.projects:
        try:
            for pipelines in ctx.client.paginate(
                f"{ctx.org_name}/{project["id"]}/_apis/build/definitions",
                paginator=paginator
            ):
                for pipeline in pipelines:
                    pipeline["node_id"] = generate_node_id(pipeline["id"], ctx.org_name + "PIPELINE")
                    pipeline["org_name"] = ctx.org_name
                    ctx.pipelines.setdefault(project["id"], []).append(pipeline)
        except Exception as e:
            if e != None:
                status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                info(f"fetch_pipelines {ctx.org_name}/{project['id']}: HTTP {status}")
            info(e)


def convert_permissions(ctx, acl: dict, ns: dict, pipeline_id: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.pipeline_permissions.setdefault(descriptor,{})[pipeline_id] = {
            "effective_allows": effective_allows
        }


def fetch_pipeline_permissions(ctx):
    ns = get_security_namespace(ctx,"Build")

    info("[+] Fetching pipelines permissions...")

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
            except Exception as e:
                if e != None:
                    status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                    info(f"fetch_pipeline_permissions {ctx.org_name}/{pipeline.get("name")}: HTTP {status}")
                info(e)