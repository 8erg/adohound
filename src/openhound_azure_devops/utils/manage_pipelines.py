from util import generate_node_id, decode_permissions
from manage_namespaces import get_security_namespace
from continuation_token_paginator import ContinuationTokenPaginator

from debugging import info_json,info

PAGINATOR = ContinuationTokenPaginator()

def fetch_pipelines(ctx: SourceContext):

    for project in ctx.projects:
        try:
            for pipelines in ctx.client.paginate(
                f"{ctx.org_name}/{project["id"]}/_apis/build/definitions",
                paginator=PAGINATOR
            ):
                for pipeline in pipelines:
                    pipeline["node_id"] = generate_node_id(pipeline["id"], ctx.org_name + "PIPELINE")
                    pipeline["org_name"] = ctx.org_name
                    pipeline["org_id"] = ctx.org_id
                    ctx.pipelines.setdefault(project["node_id"], []).append(pipeline)
        except Exception as e:
            status = e.response.status_code if hasattr(e, 'response') else 'N/A'
            info(f"fetch_pipelines {ctx.org_name}/{project['id']}: HTTP {status}")
            continue


def convert_permissions(ctx: SourceContext, acl: dict, ns: dict, pipeline_id: str, org_name: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.pipeline_permissions.setdefault(descriptor,{})[pipeline_id] = {
            "effective_allows": effective_allows
        }

def fetch_pipeline_permissions(ctx: SourceContext):
    ns = get_security_namespace(ctx,"Build")

    for project_id,pipelines in ctx.pipelines.items():
        for pipeline in pipelines:
            org_name = pipeline["org_name"]
            
            try:
                for acls in ctx.client.paginate(
                    f"{org_name}/_apis/accesscontrollists/{ns["namespaceId"]}"
                    f"?token={project_id}/{pipeline["id"]}"
                    f"&includeExtendedInfo=true",
                    paginator=PAGINATOR
                ):
                    for acl in acls:
                        convert_permissions(ctx, acl,ns, pipeline["node_id"], org_name)
            except Exception as e:
                status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                info(f"fetch_pipeline_permissions {org_name}/{pipeline['name']}: HTTP {status}")
                continue