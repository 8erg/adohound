import threading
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


def fetch_pipelines(ctx):
    info("[+] Fetching pipelines...")
    futures = []
    lock = threading.Lock()

    def _enrich(project):
        client = _thread_client(ctx)
        paginator = ContinuationTokenPaginator()
        pipelines = []
        try:
            for pipelines_page in client.paginate(
                f"{ctx.org_name}/{project['id']}/_apis/build/definitions",
                paginator=paginator
            ):
                for pipeline in pipelines_page:
                    pipeline["node_id"] = generate_node_id(pipeline["id"], ctx.org_name + "PIPELINE")
                    pipeline["org_name"] = ctx.org_name
                    pipelines.append(pipeline)
        except Exception as e:
            status = e.response.status_code if hasattr(e, 'response') else 'N/A'
            info(f"fetch_pipelines {ctx.org_name}/{project['id']}: HTTP {status}")
            info(e)
        return project["id"], pipelines

    with ThreadPoolExecutor(max_workers=10) as pool:
        for project in ctx.projects:
            futures.append(pool.submit(_enrich, project))

        for future in as_completed(futures):
            try:
                project_id, pipelines = future.result()
                if pipelines:
                    with lock:
                        ctx.pipelines.setdefault(project_id, []).extend(pipelines)
            except Exception as e:
                info(f"fetch_pipelines enrich error: {e}")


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
                status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                info(f"fetch_pipeline_permissions {ctx.org_name}/{pipeline.get("name")}: HTTP {status}")
                info(e)