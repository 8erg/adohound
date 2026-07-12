from debugging import info_json,info

def fetch_group_rules(ctx: SourceContext):
    for group_rules in ctx.user_management_client.paginate(
        f"/{ctx.org_name}/_apis/groupentitlements"
    ):
        for group_rule in group_rules:
            group_rule["org_name"] = ctx.org_name
            group_rule["org_id"] = ctx.org_id
            ctx.group_rules.append(group_rule)


def is_group_rule(group_rules:[],group: dict):
    group_rules_ids = {group_rule["group"]["originId"] for group_rule in group_rules}
    return True if group["originId"] in group_rules_ids else False

def set_descriptor_for_group_rule(groups: [], group_rule: dict):
    for group in groups:
        if group["originId"] == group_rule["group"]["originId"]:
            group_rule["descriptor"] = group["descriptor"]
