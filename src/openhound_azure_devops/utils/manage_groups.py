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
            ctx.groups.append(group)

def is_group_from_entra(group):
    return True if group["descriptor"].startswith("aadgp") else False


def get_group_identities(ctx: SourceContext, group:dict,query:str):
    for identities in ctx.graph_client.paginate(
        f"/{group["org_name"]}/_apis/identities?searchFilter=General&filterValue={group["principalName"]}&queryMembership={query}&api-version=7.1",
        data_selector="value"
    ):
        for identity in identities:
            group_identities.append(identity)


def get_group_ids_for_user(data):
    group_ids = []

    for identity in group_identities:
        principalName = data["principalName"]
        
        if any(principalName in member for member in identity["members"]):
            #info(f"{principalName} is a member of {identity["providerDisplayName"]}")
            group_ids.append(identity["id"])
    
    return group_ids

def get_group_ids_for_group(data):
    group_ids = []
    match_group_identity = next((identity for identity in group_identities if identity["id"] == data["originId"]),None)
    
    if match_group_identity != None:
        for identity in group_identities:
            if any(match_group_identity["descriptor"] in member for member in identity["members"]):
                #info(f"{data["principalName"]} is a member of {identity["providerDisplayName"]}")
                group_ids.append(identity["id"])
    
    return group_ids


def get_projects_accessible_by_group(ctx: SourceContext):
    list_descriptors = []
    project_ids = []
    
    for project in ctx.projects:
        for descriptors in ctx.graph_client.paginate(
            f"/{project["org_name"]}/_apis/graph/descriptors/{project["id"]}?api-version=7.1-preview.1"
        ):
            for descriptor in descriptors:
                list_descriptors.append(descriptor)
                info_json(descriptor)
    
    #for descriptor in list_descriptors:
    #    for groups in ctx.graph_client.paginate(
    #        f"/{ctx.org_name}/_apis/graph/groups?scopeDescriptor={descriptor}&api-version=7.1-preview.1"
    #    ):
    #        for group in groups:
    #            info_json(descriptor)