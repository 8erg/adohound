import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from debugging import info_json,info

group_identities = []


def fetch_groups(ctx: SourceContext):
    for groups in ctx.graph_client.paginate(
        f"/{ctx.org_name}/_apis/graph/groups?api-version=7.1-preview.1"
    ):
        for group in groups:
            group["org_name"] = ctx.org_name
            group["org_id"] = ctx.org_id

            get_group_identity(ctx,group,"expanded")
            ctx.groups.append(group)


def is_group_from_entra(group):
    return True if group["descriptor"].startswith("aadgp") else False


def get_group_identity(ctx: SourceContext, group:dict,query:str):
    for identities in ctx.graph_client.paginate(
        f"/{group["org_name"]}/_apis/identities?searchFilter=General&filterValue={group["principalName"]}&queryMembership={query}&api-version=7.1",
        data_selector="value"
    ):
        for identity in identities:
            group["identity"] = identity


def get_user_members_ids(ctx: SourceContext, identity):
    user_members_ids = []

    for member in identity["members"]:
        for user in ctx.users:
            if member == user["identity"]["descriptor"]:
                user_members_ids.append(user["originId"])
    
    return user_members_ids


def get_group_members_ids(ctx:SourceContext, identity):
    group_members_ids = []

    for member in identity["members"]:
        for group in ctx.groups:
            if member == group["identity"]["descriptor"]:
                group_members_ids.append(group["originId"])
    
    return group_members_ids

