from util import generate_node_id

def fetch_pipelines(ctx: SourceContext):
    for project in ctx.projects:
        project_id = project["id"]    
        
        for pipelines in ctx.client.paginate(
            f"{ctx.org_name}/{project_id}/_apis/build/definitions?api-version=7.1"
        ):
            for pipeline in pipelines:
                pipeline["id"] = generate_node_id(pipeline["id"],pipeline["createdDate"])
                pipeline["org_name"] = ctx.org_name
                pipeline["org_id"] = ctx.org_id
                ctx.pipelines.setdefault(project_id, []).append(pipeline)