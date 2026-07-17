import os
import sys
from manage_namespaces import get_security_namespace

from util import decode_permissions, generate_node_id
from debugging import info_json,info
from continuation_token_paginator import ContinuationTokenPaginator


PAGINATOR = ContinuationTokenPaginator()

def fetch_groups(ctx: SourceContext):
    paginator = ContinuationTokenPaginator()
    
    try:
        for groups in ctx.graph_client.paginate(
            f"/{ctx.org_name}/_apis/graph/groups",
            paginator=PAGINATOR,
            data_selector="value",
        ):
            for group in groups:
                group["org_name"] = ctx.org_name
                group["org_id"] = ctx.org_id
                group["node_id"] = generate_node_id(group["originId"],ctx.org_id + "GROUP")

                get_group_identity(ctx,group,"expanded")
                ctx.groups.append(group)
    except Exception as e:
        status = e.response.status_code if hasattr(e, 'response') else 'N/A'
        info(f"fetch_groups {ctx.org_name}: HTTP {status}")


def is_group_from_entra(group):
    return True if group["descriptor"].startswith("aadgp") else False


def get_group_identity(ctx: SourceContext, group:dict,query:str):
    try:
        for identities in ctx.graph_client.paginate(
            f"/{group["org_name"]}/_apis/identities?searchFilter=General&filterValue={group["principalName"]}&queryMembership={query}&api-version=7.1",
            data_selector="value"
        ):
            for identity in identities:
                group["identity"] = identity
    except Exception as e:
        status = e.response.status_code if hasattr(e, 'response') else 'N/A'
        info(f"get_group_identity {group['org_name']}/{group['principalName']}: HTTP {status}")


def get_user_members_ids(ctx: SourceContext, identity: dict):
    user_members_ids = []

    for member in identity["members"]:
        for user in ctx.users:
            if member == user["identity"]["descriptor"]:
                user_members_ids.append(user["node_id"])
    
    return user_members_ids

def get_sps_members_ids(ctx: SourceContext, identity: dict):
    sp_members_ids = []

    for member in identity["members"]:
        for sp in ctx.sps:
            if member == sp["identity"]["descriptor"]:
                sp_members_ids.append(sp["node_id"])
    
    return sp_members_ids


def get_group_members_ids(ctx:SourceContext, identity: dict):
    group_members_ids = []

    for member in identity["members"]:
        for group in ctx.groups:
            if member == group["identity"]["descriptor"]:
                group_members_ids.append(group["node_id"])
    
    return group_members_ids


def convert_permissions(ctx: SourceContext, acl: dict, ns: dict, group_id: str, org_name: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.group_permissions.setdefault(descriptor,{})[group_id] = {
            "effective_allows": effective_allows
        }

def fetch_group_permissions(ctx: SourceContext):
    identity_ns = get_security_namespace(ctx,"Identity")

    for group in ctx.groups:
        org_name = group["org_name"]

        try:
            for acls in ctx.client.paginate(
                f"{org_name}/_apis/accesscontrollists/{identity_ns["namespaceId"]}"
                f"?descriptor={group["identity"]["descriptor"]}"
                f"&includeExtendedInfo=true",
                paginator=PAGINATOR
            ):
                for acl in acls:
                    convert_permissions(ctx, acl,identity_ns, group["node_id"], org_name)
        except Exception as e:
            status = e.response.status_code if hasattr(e, 'response') else 'N/A'
            info(f"fetch_group_permissions {org_name}/{group['principalName']}: HTTP {status}")
            continue

