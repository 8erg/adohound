import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from debugging import info_json,info

#none 	        Query will not return any membership data 
#direct 	    Query will return only direct membership data 
#expanded       Query will return expanded membership data 
#expandedUp 	Query will return expanded up membership data (parents only)
#expandedDown 	Query will return expanded down membership data (children only)


group_identities = []

def get_user_identity(ctx: SourceContext, mail:str,query:str):
    for identities in ctx.graph_client.paginate(
        f"/{ctx.org_name}/_apis/identities?searchFilter=General&filterValue={mail}&queryMembership={query}&api-version=7.1",
        data_selector="value"
    ):
        for identity in identities:
            info_json(identity)


def get_group_identities(ctx: SourceContext, principalName:str,query:str):
    for identities in ctx.graph_client.paginate(
        f"/{ctx.org_name}/_apis/identities?searchFilter=General&filterValue={principalName}&queryMembership={query}&api-version=7.1",
        data_selector="value"
    ):
        for identity in identities:
            #info_json(identity)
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
    
    for identity in group_identities:
        if any(match_group_identity["descriptor"] in member for member in identity["members"]):
            #info(f"{data["principalName"]} is a member of {identity["providerDisplayName"]}")
            group_ids.append(identity["id"])
    
    return group_ids

def get_projects_accessible_by_user(ctx: SourceContext, id: str):
    project_ids = []
    
    for entitlements in ctx.user_management_client.paginate(
       f"/{ctx.org_name}/_apis/userentitlements?select=Projects&api-version=7.1-preview.3"
    ):
        for entitlement in entitlements:
            if id == entitlement["user"]["originId"]: 
                for project in entitlement["projectEntitlements"]:
                    project_ids.append(project["projectRef"]["id"])
    return project_ids

def get_projects_accessible_by_group(ctx: SourceContext):
    list_descriptors = []
    project_ids = []
    
    for project in ctx.projects:
        for descriptors in ctx.graph_client.paginate(
            f"/{ctx.org_name}/_apis/graph/descriptors/{project["id"]}?api-version=7.1-preview.1"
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


def get_agent_pool_names(data):
    info_json(data["queue"])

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