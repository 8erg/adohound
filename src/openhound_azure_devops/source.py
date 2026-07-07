from dataclasses import dataclass

import base64

import os
import sys
import dlt
import urllib.parse

from dlt.sources.rest_api import RESTClient
from openhound.core.models.entries_dataclass import Node as BaseNode


from openhound_azure_devops.main import app
from openhound_azure_devops.models.org import ADOOrg
from openhound_azure_devops.models.user import ADOUser
from openhound_azure_devops.models.group import ADOGroup
from openhound_azure_devops.models.project import ADOProject
from openhound_azure_devops.models.pipeline import ADOPipeline
from openhound_azure_devops.models.env import ADOEnv
from openhound_azure_devops.models.agentpool import ADOAgentPool
from openhound_azure_devops.models.artifact import ADOArtifact
from openhound_azure_devops.models.variable_group import ADOVariableGroup
from openhound_azure_devops.models.pat import ADOPat
from openhound_azure_devops.utils.manage_user_relations import *
from openhound_azure_devops.utils.manage_group_relations import *
from openhound_azure_devops.utils.manage_project_relations import *
from openhound_azure_devops.utils.debugging import info_json
from openhound_azure_devops.utils.util import *


#NOTE: The results are returned in pages, it could result in requiring a continuation token to retrieve the next set, got it from the doc


@dataclass
class SourceContext:
    client: RESTClient
    graph_client: RESTClient
    user_management_client : RESTClient
    org_name: str 
    org_id: str
    users: []
    groups: []
    projects: []
    pipelines: {}
    var_groups: {}


def fetch(ctx: SourceContext):
    for users in ctx.graph_client.paginate(
        f"/{ctx.org_name}/_apis/graph/users?api-version=7.1-preview.1"
    ):
        for user in users:
            ctx.users.append(user)
    
    for groups in ctx.graph_client.paginate(
       f"/{ctx.org_name}/_apis/graph/groups?api-version=7.1-preview.1"
    ):
       for group in groups:
           ctx.groups.append(group)

    for projects in ctx.client.paginate(
        f"/{ctx.org_name}/_apis/projects?api-version=7.1"
    ):
        for project in projects:
            ctx.projects.append(project)

    for project in ctx.projects:
        project_id = project["id"]    
        
        for pipelines in ctx.client.paginate(
            f"{ctx.org_name}/{project_id}/_apis/build/definitions?api-version=7.1"
        ):
            for pipeline in pipelines:
                ctx.pipelines.setdefault(project_id, []).append(pipeline)

    for project in ctx.projects:
        project_id = project["id"]    
        
        for var_groups in ctx.client.paginate(
            f"{ctx.org_name}/{project_id}/_apis/distributedtask/variablegroups?api-version=7.1",
            data="value"
        ):
            for var_group in var_groups:
                ctx.var_groups.setdefault(project_id, []).append(var_group)



@app.resource(name="organizations", parallelized=False, columns=ADOOrg)
def get_organizations(ctx: SourceContext):
    yield {
        "id": ctx.org_id,
        "name": ctx.org_name,
        "description": "",
        "user_ids": [],
        "group_ids": [],
        "project_ids": [],
        "extension_ids": [],
        "external_identity_ids": [],
    }

@app.resource(name="users", parallelized=True, columns=ADOUser)
def get_users(ctx: SourceContext):
    group_identities = []
    
    for group in ctx.groups:
        get_group_identities(ctx,group["principalName"],"expandedDown")

    for user in ctx.users:
        origin_id = user["originId"]
        principal_name = user["principalName"]

        yield {
            "id": origin_id,
            "display_name": user["displayName"] if is_uuid(principal_name) else principal_name,
            "mail": user["mailAddress"],
            "org_name": ctx.org_name,
            "linked_to_entraid" : is_user_from_entra(user),
            "pat_ids" : [],
            "member_of_group_ids": get_group_ids_for_user(user),
            "project_ids": get_projects_accessible_by_user(ctx,origin_id)
        }


#TODO : Test later with an OAuth Token from EntraID
@app.resource(name="pats", parallelized=True, columns=ADOPat)
def get_pats(ctx: SourceContext):
    for pats_page in ctx.graph_client.paginate(
        f"/{ctx.org_name}/_apis/tokens/pats?api-version=7.2-preview.1"
    ):
        for pat in pats_page:
            yield {
                "id": pat["authorizationId"],
                "name": pat["displayName"],
                "valideTo": pat["validTo"],
                "targetAccounts" : pat["targetAccounts"]
            }


@app.resource(name="groups", parallelized=True, columns=ADOGroup)
def get_groups(ctx: SourceContext):
    for group in ctx.groups:
        info(group["descriptor"])
        get_group_identities(ctx,group["principalName"],"expandedDown")
        #get_projects_accessible_by_group(ctx)
    
    for group in ctx.groups:
        yield {
            "id": group["originId"],
            "display_name": group["principalName"],
            "description": group["description"],
            "org_name": ctx.org_name,
            "member_of_group_ids": get_group_ids_for_group(group)
        }


@app.resource(name="projects", parallelized=True, columns=ADOProject)
def get_projects(ctx: SourceContext):
    for project in ctx.projects:
        project_id = project["id"]
        
        yield {
            "id": project_id,
            "name": project["name"],
            "description": project["url"],
            "visibility": project["visibility"],
            "org_name": ctx.org_name,
            "pipeline_ids": get_pipelines_for_project(ctx.pipelines.get(project_id,[])),
            "var_groups_ids": get_var_groups_for_project(ctx.var_groups.get(project_id,[]))
        }


@app.resource(name="pipelines", parallelized=True, columns=ADOPipeline)
def get_pipelines(ctx: SourceContext):
    for pipeline_list in ctx.pipelines.values():
        for pipeline in pipeline_list:
            yield {
                "id": str(pipeline["id"]),
                "name": pipeline["name"],
                "folder": pipeline.get("url"),
                "org_name": ctx.org_name,
                "pipeline_type": pipeline["type"],
                "queueStatus": pipeline["queueStatus"],
                "created_date": pipeline["createdDate"],
                "agent_pool_names": []
            }

@app.resource(name="agent_pools", parallelized=True, columns=ADOAgentPool)
def get_agent_pools(ctx: SourceContext):
    for pool_page in ctx.client.paginate(
        f"{ctx.org_name}/_apis/distributedtask/pools?api-version=7.1",
        data_selector="value",
    ):
        for pool in pool_page:
            yield {
                "id": str(pool["id"]),
                "name": pool["name"],
                "pool_type": pool["poolType"],
                "isHosted" : pool["isHosted"],
                "isLegacy" : pool["isLegacy"],
                "size": str(pool["size"]),
                "org_id": ctx.org_id,
                "agent_ids": [],
            }

@app.resource(name="variable_groups", parallelized=True, columns=ADOVariableGroup)
def get_var_groups(ctx: SourceContext):
    for var_group_list in ctx.var_groups.values():
        for var_group in var_group_list:
            yield {
                "id": str(var_group["id"]),
                "name": var_group["name"],
                "org_name": ctx.org_name,
                "description": var_group["description"],
                "created_on": var_group["createdOn"],
                "modified_on" : var_group["modifiedOn"],
                "variable_type": var_group["type"]
            }


@app.source(name="azure_devops", max_table_nesting=0)
def source(
    org_name: str = dlt.config.value,
    token: str = dlt.secrets.value,
):
    base_url = "https://dev.azure.com/"
    graph_base_url = "https://vssps.dev.azure.com/"
    user_management_url = "https://vsaex.dev.azure.com/"
    auth_header = f"Basic {base64.b64encode(f':{token}'.encode()).decode()}"

    ctx = SourceContext(
        client=RESTClient(
            base_url=base_url,
            headers={"Authorization": auth_header},
        ),
        graph_client=RESTClient(
            base_url=graph_base_url,
            headers={"Authorization": auth_header},
        ),
        user_management_client=RESTClient(
            base_url=user_management_url,
            headers={"Authorization": auth_header},
        ),
        org_name=org_name,
        org_id=BaseNode.guid("azure_devops", org_name),
        users = [],
        groups = [],
        projects = [],
        pipelines = {},
        var_groups = {}
    )
    fetch(ctx)
    return (
        get_organizations(ctx),
        get_users(ctx),
        #get_pats(ctx),
        get_groups(ctx),
        get_projects(ctx),
        get_pipelines(ctx),
        get_var_groups(ctx)
        #get_agent_pools(ctx)
    )
