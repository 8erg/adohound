from openhound_azure_devops.utils.continuation_token_paginator import ContinuationTokenPaginator
from openhound_azure_devops.utils.debugging import info,info_json


def fetch_security_namespaces(ctx):
    nbr_ns = 0
    paginator = ContinuationTokenPaginator()
    
    try:
        for namespaces in ctx.client.paginate(
            f"/{ctx.org_name}/_apis/securitynamespaces",
            paginator=paginator
        ):
            for ns in namespaces:
                ns["org_name"] = ctx.org_name
                nbr_ns += 1
                #info_json(ns)
                ctx.namespaces.append(ns)
    except Exception as e:
        response = getattr(e, "response", None)
        if response is not None:
            status = response.status_code
            info(f"fetch_security_namespaces {ctx.org_name}: HTTP {status}")
        info(e)

    return {"nbr_ns" : nbr_ns}


def get_security_namespace(ctx, name: str):
    for ns in ctx.namespaces:
        if ns["name"] == name:
            return ns