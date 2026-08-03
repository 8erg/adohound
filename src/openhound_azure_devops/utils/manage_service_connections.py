import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from dlt.sources.rest_api import RESTClient

from debugging import info_json,info
from manage_namespaces import get_security_namespace
from util import generate_node_id, decode_permissions
from continuation_token_paginator import ContinuationTokenPaginator


def fetch_service_connections(ctx):
    nbr_sc = 0
    paginator = ContinuationTokenPaginator()
    
    for project in ctx.projects:
        project_id = project.get("id")
        try:
            for service_connections in ctx.client.paginate(
                f"/{ctx.org_name}/{project_id}/_apis/serviceendpoint/endpoints",
                paginator=paginator
            ):
                for sc in service_connections:
                    sc["org_name"] = ctx.org_name
                    sc["project_id"] = project_id
                    sc["node_id"] = generate_node_id(sc.get("id"), ctx.org_name + "SC")
                    nbr_sc += 1
                
                    ctx.scs.append(sc)
        except Exception as e:
            if e.response is not None:
                status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                info(f"fetch_service_connections {ctx.org_name}/{project.get("id")}: HTTP {status}")
            info(e)
    
    return {"nbr_service_connection" : nbr_sc}


def get_service_connection_by_id(scs: list,id :str):
    for sc in scs:
        if sc.get("id") == id:
            return sc

def convert_permissions(ctx, acl: dict, ns: dict, pipeline_id: str, org_name: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        info(effective_allows)
        ctx.sc_permissions.setdefault(descriptor,{})[pipeline_id] = {
            "effective_allows": effective_allows
        }


def fetch_sc_permissions(ctx):
    pass