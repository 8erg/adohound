import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from debugging import info_json,info
from util import generate_node_id
from continuation_token_paginator import ContinuationTokenPaginator

#none 	        Query will not return any membership data 
#direct 	    Query will return only direct membership data 
#expanded       Query will return expanded membership data 
#expandedUp 	Query will return expanded up membership data (parents only)
#expandedDown 	Query will return expanded down membership data (children only)


PAGINATOR = ContinuationTokenPaginator()

def fetch_users(ctx: SourceContext):
    info("[+] Fetching users...")
    try:
        for users in ctx.graph_client.paginate(
            f"/{ctx.org_name}/_apis/graph/users",
            paginator=PAGINATOR,
        ):
            for user in users:
                user["org_name"] = ctx.org_name
                user["org_id"] = ctx.org_id
                user["node_id"] = generate_node_id(user["originId"], ctx.org_id + "USER")

                get_user_identity(ctx,user,"expanded")
                ctx.users.append(user)
    except Exception as e:
        status = e.response.status_code if hasattr(e, 'response') else 'N/A'
        info(f"fetch_users {ctx.org_name}: HTTP {status}")
        info(e)


def fetch_service_principals(ctx: SourceContext):
    info("[+] Fetching users permissions...")

    try:
        for sps in ctx.graph_client.paginate(
            f"/{ctx.org_name}/_apis/graph/serviceprincipals?api-version=7.1-preview.1",
            paginator=PAGINATOR
        ):
            for sp in sps:
                sp["org_name"] = ctx.org_name
                sp["org_id"] = ctx.org_id
                sp["node_id"] = generate_node_id(sp["originId"],ctx.org_id + "SP")
                
                get_user_identity(ctx,sp,"expanded")
                ctx.sps.append(sp)
    except Exception as e:
        status = e.response.status_code if hasattr(e, 'response') else 'N/A'
        info(f"fetch_service_principals {ctx.org_name}: HTTP {status}")
        info(e)


def get_user_identity(ctx: SourceContext, user: dict, query:str):
    try:
        for identities in ctx.graph_client.paginate(
            f"/{user["org_name"]}/_apis/identities?searchFilter=General&filterValue={user["principalName"]}&queryMembership={query}&api-version=7.1"
        ):
            for identity in identities:
                user["identity"] = identity
    except Exception as e:
        status = e.response.status_code if hasattr(e, 'response') else 'N/A'
        info(f"get_user_identity {user['org_name']}/{user['principalName']}: HTTP {status}")
        info(e)


def get_user_identity_by_descriptor(ctx: SourceContext, descriptor: str,org_name:str):
    try:
        for identity in ctx.graph_client.paginate(
            f"/{org_name}/_apis/identities?descriptors={descriptor}&queryMembership=None&api-version=7.1",
        ):
            return identity
    except Exception as e:
        status = e.response.status_code if hasattr(e, 'response') else 'N/A'
        info(f"get_user_identity_by_descriptor {org_name}: HTTP {status}")
        info(e)
