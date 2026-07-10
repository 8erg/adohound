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


def fetch_users(ctx: SourceContext):
    for users in ctx.graph_client.paginate(
        f"/{ctx.org_name}/_apis/graph/users?api-version=7.1-preview.1"
    ):
        for user in users:
            user["org_name"] = ctx.org_name
            user["org_id"] = ctx.org_id
            ctx.users.append(user)

#TODO move this its own file + need to create a sp in entraid
def fetch_service_principals(ctx: SourceContext):
    for sps in ctx.graph_client.paginate(
        f"/{ctx.org_name}/_apis/graph/serviceprincipals?api-version=7.1-preview.1"
    ):
        for sp in sps:
            info_json(sp)

def get_user_identity_by_mail(ctx: SourceContext,query:str, user: dict):
    for identities in ctx.graph_client.paginate(
        f"/{user["org_name"]}/_apis/identities?searchFilter=General&filterValue={user["mailAddress"]}&queryMembership={query}&api-version=7.1",
        data_selector="value"
    ):
        for identity in identities:
            info_json(identity)

def get_user_identity_by_descriptor(ctx: SourceContext, descriptor: str,org_name:str):
    for identity in ctx.graph_client.paginate(
        f"/{org_name}/_apis/identities?descriptors={descriptor}&queryMembership=None&api-version=7.1",
        data_selector="value"
    ):
        return identity

def is_user_from_entra(user):
    return True if user["descriptor"].startswith("aad") else False

def get_group_ids_for_user(data):
    group_ids = []

    for identity in group_identities:
        principalName = data["principalName"]
        
        if any(principalName in member for member in identity["members"]):
            #info(f"{principalName} is a member of {identity["providerDisplayName"]}")
            group_ids.append(identity["id"])
    
    return group_ids

def get_projects_accessible_by_user(ctx: SourceContext, user: dict):
    project_ids = []

    for entitlements in ctx.user_management_client.paginate(
        f"/{user["org_name"]}/_apis/userentitlements?select=Projects&api-version=7.1-preview.3"
    ):
        for entitlement in entitlements:
            if user["originId"] == entitlement["user"]["originId"]: 
                for project in entitlement["projectEntitlements"]:
                    project_ids.append(project["projectRef"]["id"])
    
    return project_ids



def get_agent_pool_names(data):
    info_json(data["queue"])
