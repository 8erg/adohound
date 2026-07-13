from util import generate_node_id

def fetch_variable_groups(ctx: SourceContext):
    for project in ctx.projects:
        for var_groups in ctx.client.paginate(
            f"{ctx.org_name}/{project["id"]}/_apis/distributedtask/variablegroups?api-version=7.1",
            data="value"
        ):
            for var_group in var_groups:
                var_group["node_id"] = generate_node_id(var_group["id"],ctx.org_id + "VARIABLEGROUP")
                var_group["org_name"] = ctx.org_name
                var_group["org_id"] = ctx.org_id
                ctx.var_groups.setdefault(project["node_id"], []).append(var_group)