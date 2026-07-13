from util import generate_node_id, decode_permissions
from manage_namespaces import get_security_namespace

from debugging import info_json,info

def fetch_pipelines(ctx: SourceContext):
    for project in ctx.projects:
        project_id = project["id"]    
        
        for pipelines in ctx.client.paginate(
            f"{ctx.org_name}/{project_id}/_apis/build/definitions?api-version=7.1"
        ):
            for pipeline in pipelines:
                pipeline["node_id"] = generate_node_id(pipeline["id"],pipeline["createdDate"])
                pipeline["org_name"] = ctx.org_name
                pipeline["org_id"] = ctx.org_id
                ctx.pipelines.setdefault(project_id, []).append(pipeline)


def convert_permissions(ctx: SourceContext, acl: dict, ns: {}, pipeline_id: str, org_name: str):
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
            
            for acls in ctx.client.paginate(
                f"{pipeline["org_name"]}/_apis/accesscontrollists/{ns["namespaceId"]}"
                f"?token={project_id}/{pipeline["id"]}"
                f"&includeExtendedInfo=true"
            ):
                for acl in acls:
                    convert_permissions(ctx, acl,ns, pipeline["node_id"], org_name)