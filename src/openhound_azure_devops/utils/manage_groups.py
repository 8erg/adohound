import os
import sys
from manage_namespaces import get_security_namespace

from util import decode_permissions, generate_node_id
from debugging import info_json,info
from continuation_token_paginator import ContinuationTokenPaginator



def fetch_groups(ctx):
    paginator = ContinuationTokenPaginator()
    
    info("[+] Fetching groups...")
    
    try:
        for groups in ctx.graph_client.paginate(
            f"/{ctx.org_name}/_apis/graph/groups",
            paginator=paginator
        ):
            for group in groups:
                group["org_name"] = ctx.org_name
                group["node_id"] = generate_node_id(group.get("originId"),ctx.org_name + "GROUP")

                get_group_identity(ctx,group,"expanded")
                ctx.groups.append(group)
    except Exception as e:
        status = e.response.status_code if hasattr(e, 'response') else 'N/A'
        info(f"fetch_groups {ctx.org_name}: HTTP {status}")
        info(e)


def get_group_identity(ctx, group:dict,query:str):
    principal_name = group.get("principalName")
    
    try:
        for identities in ctx.graph_client.paginate(
            f"/{ctx.org_name}/_apis/identities?searchFilter=General&filterValue={principal_name}&queryMembership={query}&api-version=7.1"
        ):
            for identity in identities:
                group["identity"] = identity
    except Exception as e:
        status = e.response.status_code if hasattr(e, 'response') else 'N/A'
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
    identity_ns = get_security_namespace(ctx,"Identity")

    info("[+] Fetching groups permissions...")

    for group in ctx.groups:
        try:
            for acls in ctx.client.paginate(
                f"{ctx.org_name}/_apis/accesscontrollists/{identity_ns.get("namespaceId")}"
                f"?descriptor={group.get("identity").get("descriptor")}"
                f"&includeExtendedInfo=true"
            ):
                for acl in acls:
                    convert_permissions(ctx, acl,identity_ns, group.get("node_id"))
        except Exception as e:
            status = e.response.status_code if hasattr(e, 'response') else 'N/A'
            info(f"fetch_group_permissions {ctx.org_name}/{group.get("principalName")}: HTTP {status}")
            info(e)

