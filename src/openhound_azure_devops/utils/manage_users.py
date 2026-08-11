import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from dlt.sources.rest_api import RESTClient

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from debugging import info_json,info
from util import generate_node_id
from continuation_token_paginator import ContinuationTokenPaginator

#none 	        Query will not return any membership data 
#direct 	    Query will return only direct membership data 
#expanded       Query will return expanded membership data 
#expandedUp 	Query will return expanded up membership data (parents only)
#expandedDown 	Query will return expanded down membership data (children only)


_thread_local = threading.local()
PAGINATOR = ContinuationTokenPaginator()


def _thread_graph_client(ctx):
    if not hasattr(_thread_local, "client"):
        _thread_local.client = RESTClient(
            base_url=ctx.graph_client.base_url,
            headers=dict(ctx.graph_client.headers or {}),
            auth=ctx.graph_client.auth,
        )
    return _thread_local.client


def _enrich(ctx, user):
    thread_ctx = type("_Ctx", (), {})()
    thread_ctx.org_name = ctx.org_name
    thread_ctx.graph_client = _thread_graph_client(ctx)
    get_user_identity(thread_ctx, user, "expanded")
    
    return user


def fetch_users(ctx):
    futures = []
    nbr_users = 0

    try:
        with ThreadPoolExecutor(max_workers=10) as pool:
            for users in ctx.graph_client.paginate(
                f"/{ctx.org_name}/_apis/graph/users",
                paginator=PAGINATOR,
            ):
                for user in users:
                    user["org_name"] = ctx.org_name
                    user["node_id"] = generate_node_id(user.get("originId"), ctx.org_name + "USER")
                    
                    futures.append(pool.submit(_enrich, ctx, user))
            for future in as_completed(futures):
                try:
                    user = future.result()
                    nbr_users += 1
                    
                    ctx.users.append(user)
                except Exception as e:
                    info(f"fetch_users enrich error: {e}")
    except Exception as e:
        response = getattr(e, "response", None)
        if response is not None:
            status = response.status_code
            info(f"fetch_users {ctx.org_name}: HTTP {status}")
        info(e)

    return {"nbr_users" : nbr_users}


def fetch_service_principals(ctx):
    nbr_sp = 0
    futures = []

    try:
        with ThreadPoolExecutor(max_workers=10) as pool:
            for sps in ctx.graph_client.paginate(
                f"/{ctx.org_name}/_apis/graph/serviceprincipals?api-version=7.1-preview.1",
                paginator=PAGINATOR
            ):
                for sp in sps:
                    sp["org_name"] = ctx.org_name
                    sp["node_id"] = generate_node_id(sp.get("originId"),ctx.org_name + "SP")
                    
                    futures.append(pool.submit(_enrich, ctx, sp))
            for future in as_completed(futures):
                try:
                    sp = future.result()
                    nbr_sp += 1
                    
                    ctx.sps.append(sp)
                except Exception as e:
                    info(f"fetch_service_principals enrich error: {e}")
    except Exception as e:
        response = getattr(e, "response", None)
        if response is not None:
            status = response.status_code
            info(f"fetch_service_principals {ctx.org_name}: HTTP {status}")
        info(e)

    return {"nbr_sp" : nbr_sp}


def get_user_identity(ctx, user: dict, query:str):
    try:
        for identities in ctx.graph_client.paginate(
            f"/{ctx.org_name}/_apis/identities?searchFilter=General&filterValue={user.get("principalName")}&queryMembership={query}&api-version=7.1"
        ):
            for identity in identities:
                user["identity"] = identity
    except Exception as e:
        response = getattr(e, "response", None)
        if response is not None:
            status = response.status_code
            info(f"get_user_identity {ctx.org_name}/{user.get("principalName")}: HTTP {status}")
        info(e)


def get_user_identity_by_descriptor(ctx, descriptor: str):
    try:
        for identity in ctx.graph_client.paginate(
            f"/{ctx.org_name}/_apis/identities?descriptors={descriptor}&queryMembership=None&api-version=7.1",
        ):
            return identity
    except Exception as e:
        response = getattr(e, "response", None)
        if response is not None:
            status = response.status_code
            info(f"get_user_identity_by_descriptor {ctx.org_name}: HTTP {status}")
        info(e)
