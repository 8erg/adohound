import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from debugging import info_json,info
from util import generate_node_id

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
            user["node_id"] = generate_node_id(user["originId"], ctx.org_id + "USER")

            get_user_identity(ctx,user,"expanded")
            ctx.users.append(user)

#TODO move this its own file + need to create a sp in entraid
def fetch_service_principals(ctx: SourceContext):
    for sps in ctx.graph_client.paginate(
        f"/{ctx.org_name}/_apis/graph/serviceprincipals?api-version=7.1-preview.1"
    ):
        for sp in sps:
            sp["org_name"] = ctx.org_name
            sp["org_id"] = ctx.org_id
            sp["node_id"] = generate_node_id(sp["originId"],ctx.org_id + "SP")
            
            get_user_identity(ctx,sp,"expanded")
            ctx.users.append(sp)

def get_user_identity(ctx: SourceContext, user: dict, query:str):
    for identities in ctx.graph_client.paginate(
        f"/{user["org_name"]}/_apis/identities?searchFilter=General&filterValue={user["principalName"]}&queryMembership={query}&api-version=7.1",
        data_selector="value"
    ):
        for identity in identities:
            user["identity"] = identity

def get_user_identity_by_descriptor(ctx: SourceContext, descriptor: str,org_name:str):
    for identity in ctx.graph_client.paginate(
        f"/{org_name}/_apis/identities?descriptors={descriptor}&queryMembership=None&api-version=7.1",
        data_selector="value"
    ):
        return identity

def is_user_from_entra(user):
    return True if user["descriptor"].startswith("aad") else False

def get_agent_pool_names(data):
    info_json(data["queue"])
