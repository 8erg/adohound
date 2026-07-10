from util import generate_node_id

def fetch_variable_groups(ctx: SourceContext):
    for project in ctx.projects:
        project_id = project["id"]    
        
        for var_groups in ctx.client.paginate(
            f"{ctx.org_name}/{project_id}/_apis/distributedtask/variablegroups?api-version=7.1",
            data="value"
        ):
            for var_group in var_groups:
                var_group["id"] = generate_node_id(var_group["id"],var_group["createdOn"])
                var_group["org_name"] = ctx.org_name
                var_group["org_id"] = ctx.org_id
                ctx.var_groups.setdefault(project_id, []).append(var_group)