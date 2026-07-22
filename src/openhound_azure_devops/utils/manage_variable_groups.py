import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from dlt.sources.rest_api import RESTClient

from util import generate_node_id,decode_permissions
from debugging import info_json,info
from manage_namespaces import get_security_namespace

from continuation_token_paginator import ContinuationTokenPaginator
import urllib.parse


_thread_local = threading.local()


def _thread_client(ctx):
    if not hasattr(_thread_local, "client"):
        _thread_local.client = RESTClient(
            base_url=ctx.client.base_url,
            headers=dict(ctx.client.headers or {}),
            auth=ctx.client.auth,
        )
    return _thread_local.client


def fetch_variable_groups(ctx):
    info("[+] Fetching variable groups...")
    futures = []
    lock = threading.Lock()

    def _enrich(project):
        client = _thread_client(ctx)
        paginator = ContinuationTokenPaginator()
        var_groups = []
        project_id = project.get("id")
        try:
            for var_groups_page in client.paginate(
                f"{ctx.org_name}/{project_id}/_apis/distributedtask/variablegroups",
                paginator=paginator
            ):
                for var_group in var_groups_page:
                    var_group["node_id"] = generate_node_id(var_group.get("id"),ctx.org_name + "VARIABLEGROUP")
                    var_group["org_name"] = ctx.org_name
                    var_groups.append(var_group)
        except Exception as e:
            status = e.response.status_code if hasattr(e, 'response') else 'N/A'
            info(f"fetch_variable_groups {ctx.org_name}/{project_id}: HTTP {status}")
            info(e)
        return project_id, var_groups

    with ThreadPoolExecutor(max_workers=10) as pool:
        for project in ctx.projects:
            futures.append(pool.submit(_enrich, project))

        for future in as_completed(futures):
            try:
                project_id, var_groups = future.result()
                if var_groups:
                    with lock:
                        ctx.var_groups.setdefault(project_id, []).extend(var_groups)
            except Exception as e:
                info(f"fetch_variable_groups enrich error: {e}")


def convert_permissions(ctx, acl: dict, ns: dict, vg_id: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.vg_permissions.setdefault(descriptor,{})[vg_id] = {
            "effective_allows": effective_allows
        }


def fetch_vg_permissions(ctx):
    ns = get_security_namespace(ctx,"Library")

    info("[+] Fetching variable groups permissions...")

    for project_id,var_groups in ctx.var_groups.items():
        for vg in var_groups:
            try:
                for acls in ctx.client.paginate(
                    f"{ctx.org_name}/_apis/accesscontrollists/{ns.get("namespaceId")}"
                    f"?token=Library/{project_id}/VariableGroup/{vg.get("id")}"
                    f"&includeExtendedInfo=true"
                ):
                    for acl in acls:
                        convert_permissions(ctx, acl,ns, vg.get("node_id"))
            except Exception as e:
                status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                info(f"fetch_vg_permissions {ctx.org_name}/{vg['name']}: HTTP {status}")
                info(e)
