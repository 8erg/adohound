from manage_namespaces import get_security_namespace
from debugging import info_json,info
from util import decode_permissions, generate_node_id


def fetch_projects(ctx: SourceContext):
    for projects in ctx.client.paginate(
        f"/{ctx.org_name}/_apis/projects?api-version=7.1"
    ):
        for project in projects:
            project["org_name"] = ctx.org_name
            project["org_id"] = ctx.org_id
            project["node_id"] = generate_node_id(project["id"], ctx.org_id + "PROJECT")
            ctx.projects.append(project)

def get_project_node_id(projects: [], id: str):
    for project in projects:
        if project["id"] == id:
            return project["node_id"]

def get_pipelines_for_project(pipelines):
    pipeline_ids = []

    for pipeline in pipelines:
        pipeline_ids.append(pipeline["node_id"])
    
    return pipeline_ids

def get_var_groups_for_project(var_groups):
    var_groups_ids = []

    for var_group in var_groups:
        var_groups_ids.append(var_group["node_id"])
    
    return var_groups_ids


def convert_permissions(ctx: SourceContext, acl: dict, ns: {}, project_id: str, org_name: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.project_permissions.setdefault(descriptor,{})[project_id] = {
            "effective_allows": effective_allows
        }


def fetch_project_permissions(ctx: SourceContext):
    project_ns = get_security_namespace(ctx,"Project")

    for project in ctx.projects:
        org_name = project["org_name"]
        token = f"$PROJECT:vstfs:///Classification/TeamProject/{project["id"]}"

        for acls in ctx.client.paginate(
            f"{org_name}/_apis/accesscontrollists/{project_ns["namespaceId"]}"
            f"?token={token}&includeExtendedInfo=true&api-version=7.1"
        ):
            for acl in acls:
                convert_permissions(ctx, acl,project_ns, project["node_id"], org_name)

