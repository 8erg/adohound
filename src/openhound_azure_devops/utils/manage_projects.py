from manage_users import get_user_identity_by_descriptor
from manage_namespaces import get_security_namespace
from debugging import info_json,info
from util import decode_permissions


def fetch_projects(ctx: SourceContext):
    for projects in ctx.client.paginate(
        f"/{ctx.org_name}/_apis/projects?api-version=7.1"
    ):
        for project in projects:
            project["org_name"] = ctx.org_name
            project["org_id"] = ctx.org_id
            ctx.projects.append(project)

def get_pipelines_for_project(pipelines):
    pipeline_ids = []

    for pipeline in pipelines:
        pipeline_ids.append(str(pipeline["id"]))
    
    return pipeline_ids

def get_var_groups_for_project(var_groups):
    var_groups_ids = []

    for var_group in var_groups:
        var_groups_ids.append(str(var_group["id"]))
    
    return var_groups_ids


def filter_permissions(ctx: SourceContext, acl: dict, ns: {}, project_id: str, org_name: str):
    users_project_permissions = {}
    groups_project_permissions = {}

    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        identity = get_user_identity_by_descriptor(ctx,descriptor,org_name)[0]
        identity_type = identity["properties"]["SchemaClassName"]["$value"]

        if identity_type == "User":
            ctx.users_project_permissions.setdefault(identity["subjectDescriptor"],{})[project_id] = {
                "effective_allows": effective_allows
            }
        else:
            ctx.groups_project_permissions.setdefault(identity["subjectDescriptor"],{})[project_id] = {
                "effective_allows": effective_allows
            }


def fetch_project_permissions(ctx: SourceContext):
    project_ns = get_security_namespace(ctx,"Project")

    for project in ctx.projects:
        project_id = project["id"]
        project_name = project["name"]
        org_name = project["org_name"]
        token = f"$PROJECT:vstfs:///Classification/TeamProject/{project_id}"

        for acls in ctx.client.paginate(
            f"{org_name}/_apis/accesscontrollists/{project_ns["namespaceId"]}"
            f"?token={token}&includeExtendedInfo=true&api-version=7.1"
        ):
            for acl in acls:
                filter_permissions(ctx, acl,project_ns, project_id, org_name)