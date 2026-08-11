from debugging import info_json, info
from util import decode_permissions, generate_node_id
from manage_namespaces import get_security_namespace
from continuation_token_paginator import ContinuationTokenPaginator


def fetch_orgs(ctx):
    nbr_org = 0
    paginator = ContinuationTokenPaginator()
    
    if not ctx.org_name:
        try:
            for orgs in ctx.org_management_client.paginate(
                f"/_apis/accounts",
                paginator=paginator
            ):
                for org in orgs:
                    org["node_id"] =  generate_node_id(org["AccountName"], "ORG")
                    nbr_org += 1
                    
                    ctx.orgs.append(org)
        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                info(f"fetch_orgs: HTTP {status}")
            info(e)
    else:
        nbr_org += 1
        ctx.orgs.append({
            "node_id" : generate_node_id(ctx.org_name, "ORG"),
            "AccountId" : "",
            "AccountName": ctx.org_name
        })

    return {"nbr_orgs" : nbr_org}


def convert_permissions(ctx, acl: dict, ns: dict, org_id: str, org_name: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.org_permissions.setdefault(descriptor,{})[org_id] = {
            "effective_allows": effective_allows
        }


def fetch_org_permissions(ctx):
    nbr_perm = 0
    ns = get_security_namespace(ctx,"Collection")

    for org in ctx.orgs:
        org_id = org["AccountId"]
        org_name = org["AccountName"]

        try:
            for acls in ctx.client.paginate(
                f"{org_name}/_apis/accesscontrollists/{ns["namespaceId"]}"
                f"?includeExtendedInfo=true"
            ):
                for acl in acls:
                    convert_permissions(ctx, acl,ns, org_id, org_name)
                    nbr_perm += 1
        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                info(f"fetch_org_permissions {org_name}: HTTP {status}")
            info(e)

    return {"nbr_org_permissions" : nbr_perm}

