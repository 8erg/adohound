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
from openhound_azure_devops.utils.manage_relations import *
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



@app.resource(name="organizations", parallelized=False, columns=ADOOrg)
def organizations(ctx: SourceContext):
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
def users(ctx: SourceContext):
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
            "org_id": ctx.org_id,
            "pat_ids" : [],
            "member_of_group_ids": get_group_ids_for_user(user),
            "project_ids": get_projects_accessible_by_user(ctx,origin_id)
        }


#TODO : Test later with an OAuth Token from EntraID
@app.resource(name="pats", parallelized=True, columns=ADOPat)
def pats(ctx: SourceContext):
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
def groups(ctx: SourceContext):
    for group in ctx.groups:
        get_group_identities(ctx,group["principalName"],"expandedDown")
        #get_projects_accessible_by_group(ctx)
        
    for group in ctx.groups:
        yield {
            "id": group["originId"],
            "display_name": group["principalName"],
            "description": group["description"],
            "org_id": ctx.org_id,
            "member_of_group_ids": get_group_ids_for_group(group),
        }


@app.resource(name="projects", parallelized=True, columns=ADOProject)
def projects(ctx: SourceContext):
    for project in ctx.projects:
        project_id = project["id"]
        
        yield {
            "id": project_id,
            "name": project["name"],
            "description": project["url"],
            "visibility": project["visibility"],
            "org_id": ctx.org_id,
            "pipeline_ids": get_pipelines_for_project(ctx.pipelines.get(project_id,[]))
        }


@app.resource(name="pipelines", parallelized=True, columns=ADOPipeline)
def pipelines(ctx: SourceContext):
    for pipeline_list in ctx.pipelines.values():
        for pipeline in pipeline_list:
            yield {
                "id": str(pipeline["id"]),
                "name": pipeline["name"],
                "folder": pipeline.get("url"),
                "org_id": ctx.org_id,
                "pipeline_type": pipeline["type"],
                "queueStatus": pipeline["queueStatus"],
                "created_date": pipeline["createdDate"],
                "agent_pool_names": []
            }

@app.resource(name="agent_pools", parallelized=True, columns=ADOAgentPool)
def agent_pools(ctx: SourceContext):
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

@app.resource(name="variable_group", parallelized=True, columns=ADOVariableGroup)
def variable_groups(ctx: SourceContext):
    project_ids = []
    
    for project_page in ctx.client.paginate(
        f"/{ctx.org_name}/_apis/projects?api-version=7.1",
        data_selector="value",
    ):
        for project in project_page:
            project_ids.append(project["id"])
        
    for pool_page in ctx.client.paginate(
        f"{ctx.org_name}/{project}/_apis/distributedtask/variablegroups?api-version=7.1",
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
        pipelines = {}
    )
    fetch(ctx)
    return (
        organizations(ctx),
        users(ctx),
        #pats(ctx),
        groups(ctx),
        projects(ctx),
        pipelines(ctx),
        #agent_pools(ctx)
    )
