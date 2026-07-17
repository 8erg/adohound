from debugging import info_json,info
from continuation_token_paginator import ContinuationTokenPaginator

PAGINATOR = ContinuationTokenPaginator()

def fetch_security_namespaces(ctx: SourceContext):
    try:
        for namespaces in ctx.client.paginate(
            f"/{ctx.org_name}/_apis/securitynamespaces",
            paginator=PAGINATOR
        ):
            for ns in namespaces:
                ns["org_name"] = ctx.org_name
                ns["org_id"] = ctx.org_id
                ctx.namespaces.append(ns)
    except Exception as e:
        status = e.response.status_code if hasattr(e, 'response') else 'N/A'
        info(f"fetch_security_namespaces {ctx.org_name}: HTTP {status}")

def get_security_namespace(ctx: SourceContext, name: str):
    for ns in ctx.namespaces:
        if ns["name"] == name:
            return ns