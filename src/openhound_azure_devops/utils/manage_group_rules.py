import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from debugging import info_json,info
from continuation_token_paginator import ContinuationTokenPaginator


def fetch_group_rules(ctx):
    paginator = ContinuationTokenPaginator()
    
    try:
        for group_rules in ctx.user_management_client.paginate(
            f"/{ctx.org_name}/_apis/groupentitlements",
            paginator=paginator
        ):
            for group_rule in group_rules:
                ctx.group_rules.append(group_rule)
    except Exception as e:
        response = getattr(e, "response", None)
        if response is not None:
            status = response.status_code
            info(f"fetch_group_rules {ctx.org_name}: HTTP {status}")
        info(e)


def is_group_rule(group_rules: list,group: dict):
    group_rules_ids = {group_rule.get("group").get("originId") for group_rule in group_rules}
    return True if group.get("originId") in group_rules_ids else False


def set_descriptor_for_group_rule(groups: list, group_rule: dict):
    for group in groups:
        if group.get("originId") == group_rule.get("group").get("originId"):
            group_rule["descriptor"] = group.get("descriptor")
