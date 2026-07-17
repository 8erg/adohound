import os
import sys
from debugging import info_json,info
from manage_namespaces import get_security_namespace
from util import generate_node_id, decode_permissions
from continuation_token_paginator import ContinuationTokenPaginator

PAGINATOR = ContinuationTokenPaginator()

def fetch_service_connections(ctx: SourceContext):
    for project in ctx.projects:
        try:
            for service_connections in ctx.client.paginate(
                f"/{ctx.org_name}/{project["id"]}/_apis/serviceendpoint/endpoints",
                paginator=PAGINATOR
            ):
                for sc in service_connections:
                    sc["org_name"] = ctx.org_name
                    sc["org_id"] = ctx.org_id
                    sc["node_id"] = generate_node_id(sc["id"], ctx.org_id + "SC")

                    ctx.scs.append(sc)
        except Exception as e:
            status = e.response.status_code if hasattr(e, 'response') else 'N/A'
            info(f"fetch_service_connections {ctx.org_name}/{project['id']}: HTTP {status}")
            continue


def convert_permissions(ctx: SourceContext, acl: dict, ns: dict, pipeline_id: str, org_name: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        info(effective_allows)
        #ctx.pipeline_permissions.setdefault(descriptor,{})[pipeline_id] = {
        #    "effective_allows": effective_allows
        #}

def fetch_sc_permissions(ctx: SourceContext):
    ns = get_security_namespace(ctx,"ServiceEndpoints")

    for sc in ctx.scs:
        org_name = sc["org_name"]
        
        try:
            for acls in ctx.client.paginate(
                f"{org_name}/_apis/accesscontrollists/{ns["namespaceId"]}"
                f"?token={sc["serviceEndpointProjectReferences"][0]["projectReference"]["id"]}/{sc["id"]}"
                f"&includeExtendedInfo=true",
                paginator=PAGINATOR
            ):
                for acl in acls:
                    info_json(acl)
                    convert_permissions(ctx, acl,ns, sc["node_id"], org_name)
        except Exception as e:
            status = e.response.status_code if hasattr(e, 'response') else 'N/A'
            info(f"fetch_sc_permissions {org_name}/{sc['name']}: HTTP {status}")
            continue