import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from dlt.sources.rest_api import RESTClient

from debugging import info_json,info
from manage_namespaces import get_security_namespace
from util import generate_node_id, decode_permissions
from continuation_token_paginator import ContinuationTokenPaginator


_thread_local = threading.local()


def _thread_client(ctx):
    if not hasattr(_thread_local, "client"):
        _thread_local.client = RESTClient(
            base_url=ctx.client.base_url,
            headers=dict(ctx.client.headers or {}),
            auth=ctx.client.auth,
        )
    return _thread_local.client


def fetch_service_connections(ctx):
    info("[+] Fetching service connections...")
    futures = []
    lock = threading.Lock()

    def _enrich(project):
        client = _thread_client(ctx)
        paginator = ContinuationTokenPaginator()
        scs = []
        try:
            for service_connections in client.paginate(
                f"/{ctx.org_name}/{project.get("id")}/_apis/serviceendpoint/endpoints",
                paginator=paginator
            ):
                for sc in service_connections:
                    sc["org_name"] = ctx.org_name
                    sc["node_id"] = generate_node_id(sc["id"], ctx.org_name + "SC")
                    info_json(sc)
                    scs.append(sc)
        except Exception as e:
            status = e.response.status_code if hasattr(e, 'response') else 'N/A'
            info(f"fetch_service_connections {ctx.org_name}/{project.get("id")}: HTTP {status}")
            info(e)
        return scs

    with ThreadPoolExecutor(max_workers=10) as pool:
        for project in ctx.projects:
            futures.append(pool.submit(_enrich, project))

        for future in as_completed(futures):
            try:
                scs = future.result()
                if scs:
                    with lock:
                        ctx.scs.extend(scs)
            except Exception as e:
                info(f"fetch_service_connections enrich error: {e}")


def get_service_connection_by_id(scs: list,id :str):
    for sc in scs:
        if sc.get("id") == id:
            return sc

def convert_permissions(ctx, acl: dict, ns: dict, pipeline_id: str, org_name: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        info(effective_allows)
        #ctx.pipeline_permissions.setdefault(descriptor,{})[pipeline_id] = {
        #    "effective_allows": effective_allows
        #}


def fetch_sc_permissions(ctx):
    sc = {"name": ""}
    ns = get_security_namespace(ctx,"ServiceEndpoints")

    info("[+] Fetching Service Connections Permissions...")

    try:
        for acls in ctx.client.paginate(
            f"{ctx.org_name}/_apis/accesscontrollists/{ns["namespaceId"]}"
            #f"?token=endpoints/Collection//{sc["id"]}"
            f"?includeExtendedInfo=true"
        ):
            for acl in acls:
                parts = acl["token"].split("/")
                
                if len(parts) == 2:
                    continue
                if len(parts) == 3:
                    sc_id = parts[2]
                
                sc = get_service_connection_by_id(ctx.scs,sc_id)
                #info(sc_id)
                info_json(acl)
                #convert_permissions(ctx, acl,ns, sc["node_id"], ctx.org_name)
    except Exception as e:
        status = e.response.status_code if hasattr(e, 'response') else 'N/A'
        info(f"fetch_sc_permissions {ctx.org_name}/{sc['name']}: HTTP {status}")
        info(e)