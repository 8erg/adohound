from debugging import info_json,info
from continuation_token_paginator import ContinuationTokenPaginator


def fetch_security_namespaces(ctx):
    paginator = ContinuationTokenPaginator()

    info("[+] Fetching namespaces...")
    
    try:
        for namespaces in ctx.client.paginate(
            f"/{ctx.org_name}/_apis/securitynamespaces",
            paginator=paginator
        ):
            for ns in namespaces:
                ns["org_name"] = ctx.org_name
                ctx.namespaces.append(ns)
    except Exception as e:
        if e != None:
            status = e.response.status_code if hasattr(e, 'response') else 'N/A'
            info(f"fetch_security_namespaces {ctx.org_name}: HTTP {status}")
        info(e)


def get_security_namespace(ctx, name: str):
    for ns in ctx.namespaces:
        if ns["name"] == name:
            return ns