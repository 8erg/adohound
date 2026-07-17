from debugging import info_json,info
from continuation_token_paginator import ContinuationTokenPaginator

PAGINATOR = ContinuationTokenPaginator()

def fetch_security_namespaces(ctx: SourceContext):

    for namespaces in ctx.client.paginate(
        f"/{ctx.org_name}/_apis/securitynamespaces",
        paginator=PAGINATOR
    ):
        for ns in namespaces:
            ns["org_name"] = ctx.org_name
            ns["org_id"] = ctx.org_id
            ctx.namespaces.append(ns)

def get_security_namespace(ctx: SourceContext, name: str):
    for ns in ctx.namespaces:
        if ns["name"] == name:
            return ns