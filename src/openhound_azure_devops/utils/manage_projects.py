from manage_namespaces import get_security_namespace
from debugging import info_json,info
from util import decode_permissions, generate_node_id
from continuation_token_paginator import ContinuationTokenPaginator


def fetch_projects(ctx: SourceContext):
    paginator = ContinuationTokenPaginator()
    
    info("[+] Fetching projects...")
    
    try:
        for projects in ctx.client.paginate(
            f"/{ctx.org_name}/_apis/projects",
            paginator=paginator
        ):
            for project in projects:
                project["org_name"] = ctx.org_name
                project["org_id"] = ctx.org_id
                project["node_id"] = generate_node_id(project["id"], ctx.org_id + "PROJECT")
                ctx.projects.append(project)
    except Exception as e:
        status = e.response.status_code if hasattr(e, 'response') else 'N/A'
        info(f"fetch_projects {ctx.org_name}: HTTP {status}")
        info(e)


def get_project_node_id(projects: list, id: str):
    for project in projects:
        if project["id"] == id:
            return project["node_id"]


def get_pipelines_for_project(pipelines: list):
    pipeline_ids = []

    for pipeline in pipelines:
        pipeline_ids.append(pipeline["node_id"])
    
    return pipeline_ids


def get_var_groups_for_project(var_groups: list):
    var_groups_ids = []

    for var_group in var_groups:
        var_groups_ids.append(var_group["node_id"])
    
    return var_groups_ids


def convert_permissions(ctx: SourceContext, acl: dict, ns: dict, project_id: str, org_name: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.project_permissions.setdefault(descriptor,{})[project_id] = {
            "effective_allows": effective_allows
        }


def fetch_project_permissions(ctx: SourceContext):
    project_ns = get_security_namespace(ctx,"Project")

    info("[+] Fetching project permissions...")

    for project in ctx.projects:
        org_name = project["org_name"]
        token = f"$PROJECT:vstfs:///Classification/TeamProject/{project["id"]}"

        try:
            for acls in ctx.client.paginate(
                f"{org_name}/_apis/accesscontrollists/{project_ns["namespaceId"]}"
                f"?token={token}&includeExtendedInfo=true",
            ):
                for acl in acls:
                    convert_permissions(ctx, acl,project_ns, project["node_id"], org_name)
        except Exception as e:
            status = e.response.status_code if hasattr(e, 'response') else 'N/A'
            info(f"fetch_project_permissions {org_name}/{project['name']}: HTTP {status}")
            info(e)

