
from debugging import info_json,info,warn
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
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                warn(f"fetch_service_connections {ctx.org_name}/{project.get("id")}: HTTP {status}")
            warn(e)
    
    return {"nbr_service_connection" : nbr_sc}


def get_service_connection_by_id(scs: list,id :str):
    for sc in scs:
        if sc.get("id") == id:
            return sc

def convert_permissions(ctx, acl: dict, ns: dict, sc: dict):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        info(effective_allows)
        ctx.sc_permissions.setdefault(descriptor,{})[sc.get("node_id")] = {
            "effective_allows": effective_allows,
            "project_id" : sc.get("project_id")
        }

def fetch_sc_permissions(ctx):
    nbr_perm = 0
    ns = get_security_namespace(ctx,"ServiceEndpoints")

    for sc in ctx.scs:
        try:
            acls = ctx.client.get(
                f"{ctx.org_name}/_apis/accesscontrollists/{ns.get("namespaceId")}"
                f"?token=endpoints/{sc.get("project_id")}/{sc.get("id")}"
                f"&includeExtendedInfo=true").json().get("value",[])

            for acl in acls:
                convert_permissions(ctx, acl,ns, sc)
                nbr_perm += 1
        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                warn(f"fetch_sc_permissions {ctx.org_name}/{sc.get("name")}: HTTP {status}")
            warn(e)

    return {"nbr_sc_permissions" : nbr_perm}

