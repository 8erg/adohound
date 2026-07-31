from manage_namespaces import get_security_namespace
from debugging import info_json,info
from util import decode_permissions, generate_node_id
from continuation_token_paginator import ContinuationTokenPaginator


def fetch_projects(ctx):
    nbr_projects = 0
    paginator = ContinuationTokenPaginator()
    
    try:
        for projects in ctx.client.paginate(
            f"/{ctx.org_name}/_apis/projects",
            paginator=paginator
        ):
            for project in projects:
                project["org_name"] = ctx.org_name
                project["node_id"] = generate_node_id(project.get("id"), ctx.org_name + "PROJECT")
                nbr_projects += 1
                
                ctx.projects.append(project)
    except Exception as e:
        if e.response is not None:
            status = e.response.status_code if hasattr(e, 'response') else 'N/A'
            info(f"fetch_projects {ctx.org_name}: HTTP {status}")
        info(e)
    return {"nbr_projects" : nbr_projects}


def get_list_project_ids(projects: list, listProjRef: list):
    project_ids = []
    
    for project in projects:
        for projRef in listProjRef:
            if project.get("id") == projRef.get("projectReference",{}).get("id",""):
                project_ids.append(project.get("node_id"))

    return project_ids


def get_pipelines_for_project(pipelines: list):
    pipeline_ids = []

    for pipeline in pipelines:
        pipeline_ids.append(pipeline.get("node_id"))
    
    return pipeline_ids


def get_var_groups_for_project(var_groups: list):
    var_groups_ids = []

    for var_group in var_groups:
        var_groups_ids.append(var_group.get("node_id"))
    
    return var_groups_ids


def convert_permissions(ctx, acl: dict, ns: dict, project_id: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.project_permissions.setdefault(descriptor,{})[project_id] = {
            "effective_allows": effective_allows
        }


def fetch_project_permissions(ctx):
    nbr_perm = 0
    project_ns = get_security_namespace(ctx,"Project")

    for project in ctx.projects:
        token = f"$PROJECT:vstfs:///Classification/TeamProject/{project.get("id")}"

        try:
            for acls in ctx.client.paginate(
                f"{ctx.org_name}/_apis/accesscontrollists/{project_ns.get("namespaceId")}"
                f"?token={token}&includeExtendedInfo=true",
            ):
                for acl in acls:
                    convert_permissions(ctx, acl,project_ns, project.get("node_id"))
                    nbr_perm += 1
        except Exception as e:
            if e.response is not None:
                status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                info(f"fetch_project_permissions {ctx.org_name}/{project.get("name")}: HTTP {status}")
            info(e)
    
    return {"nbr_project_permissions" : nbr_perm}

