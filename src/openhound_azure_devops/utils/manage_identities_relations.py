import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from debugging import debug

#none 	        Query will not return any membership data 
#direct 	    Query will return only direct membership data 
#expanded       Query will return expanded membership data 
#expandedUp 	Query will return expanded up membership data (parents only)
#expandedDown 	Query will return expanded down membership data (children only)


group_identities = []

def user_identity(ctx: SourceContext, mail:str,query:str):
    for identities in ctx.graph_client.paginate(
        f"/{ctx.org_name}/_apis/identities?searchFilter=General&filterValue={mail}&queryMembership={query}&api-version=7.1",
        data_selector="value"
    ):
        for identity in identities:
            debug(identity)


def group_identity(ctx: SourceContext, name:str,query:str):
    for identities in ctx.graph_client.paginate(
        f"/{ctx.org_name}/_apis/identities?searchFilter=General&filterValue={name}&queryMembership={query}&api-version=7.1",
        data_selector="value"
    ):
        for identity in identities:
            group_identities.append(identity)

def get_user_groups(user):
    group_ids = []
    
    for identity in group_identities:
        principalName = user["principalName"]
        if any(principalName in member for member in identity["members"]):
            group_id = identity["id"]
            print(f"user {principalName} is a member of GROUP ID : {group_id}")
            group_ids.append(group_id)
    
    return group_ids