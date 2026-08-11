import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from dlt.sources.rest_api import RESTClient

from manage_namespaces import get_security_namespace

from util import decode_permissions, generate_node_id
from debugging import info_json,info
from continuation_token_paginator import ContinuationTokenPaginator


_thread_local = threading.local()


def _thread_graph_client(ctx):
    if not hasattr(_thread_local, "graph_client"):
        _thread_local.graph_client = RESTClient(
            base_url=ctx.graph_client.base_url,
            headers=dict(ctx.graph_client.headers or {}),
            auth=ctx.graph_client.auth,
        )
    return _thread_local.graph_client


def _enrich_group(ctx, group):
    thread_ctx = type("_Ctx", (), {})()
    thread_ctx.org_name = ctx.org_name
    thread_ctx.graph_client = _thread_graph_client(ctx)
    get_group_identity(thread_ctx, group, "expanded")
    
    return group


def fetch_groups(ctx):
    futures = []
    nbr_group = 0

    try:
        with ThreadPoolExecutor(max_workers=10) as pool:
            for groups in ctx.graph_client.paginate(
                f"/{ctx.org_name}/_apis/graph/groups",
                paginator=ContinuationTokenPaginator()
            ):
                for group in groups:
                    group["org_name"] = ctx.org_name
                    group["node_id"] = generate_node_id(group.get("originId"),ctx.org_name + "GROUP")
                    
                    futures.append(pool.submit(_enrich_group, ctx, group))
            
            for future in as_completed(futures):
                try:
                    group = future.result()
                    nbr_group += 1

                    ctx.groups.append(group)
                except Exception as e:
                    info(f"fetch_groups enrich error: {e}")
    except Exception as e:
        response = getattr(e, "response", None)
        if response is not None:
            status = response.status_code
            info(f"fetch_groups {ctx.org_name}: HTTP {status}")
        info(e)

    return {"nbr_groups": nbr_group}


def get_group_identity(ctx, group:dict,query:str):
    principal_name = group.get("principalName")
    
    try:
        for identities in ctx.graph_client.paginate(
            f"/{ctx.org_name}/_apis/identities?searchFilter=General&filterValue={principal_name}&queryMembership={query}&api-version=7.1"
        ):
            for identity in identities:
                group["identity"] = identity
    except Exception as e:
        response = getattr(e, "response", None)
        if response is not None:
            status = response.status_code
            info(f"get_group_identity {ctx.org_name}/{principal_name}: HTTP {status}")
        info(e)


def get_user_members_ids(ctx, identity: dict):
    user_members_ids = []

    for member in identity.get("members",[]):
        for user in ctx.users:
            if member == user.get("identity").get("descriptor"):
                user_members_ids.append(user.get("node_id"))
    
    return user_members_ids


def get_sps_members_ids(ctx, identity: dict):
    sp_members_ids = []

    for member in identity.get("members",[]):
        for sp in ctx.sps:
            if member == sp.get("identity").get("descriptor"):
                sp_members_ids.append(sp.get("node_id"))
    
    return sp_members_ids


def get_group_members_ids(ctx, identity: dict):
    group_members_ids = []

    for member in identity.get("members",[]):
        for group in ctx.groups:
            if member == group.get("identity").get("descriptor"):
                group_members_ids.append(group.get("node_id"))
    
    return group_members_ids


def convert_permissions(ctx, acl: dict, ns: dict, group_id: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.group_permissions.setdefault(descriptor,{})[group_id] = {
            "effective_allows": effective_allows
        }

def fetch_group_permissions(ctx):
    nbr_perm = 0
    identity_ns = get_security_namespace(ctx,"Identity")

    for group in ctx.groups:
        try:
            for acls in ctx.client.paginate(
                f"{ctx.org_name}/_apis/accesscontrollists/{identity_ns.get("namespaceId")}"
                f"?descriptor={group.get("identity").get("descriptor")}"
                f"&includeExtendedInfo=true"
            ):
                for acl in acls:
                    convert_permissions(ctx, acl,identity_ns, group.get("node_id"))
                    nbr_perm += 1
        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                info(f"fetch_group_permissions {ctx.org_name}/{group.get("principalName")}: HTTP {status}")
            info(e)

    return {"nbr_group_permissions" : nbr_perm}