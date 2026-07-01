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
from openhound_azure_devops.models.pat import ADOPat
from openhound_azure_devops.utils.manage_identities_relations import *
from openhound_azure_devops.utils.util import is_uuid


#NOTE: The results are returned in pages, it could result in requiring a continuation token to retrieve the next set, got it from the doc


@dataclass
class SourceContext:
    client: RESTClient
    graph_client: RESTClient
    org_name: str 
    org_id: str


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
    
    for group_page in ctx.graph_client.paginate(
       f"/{ctx.org_name}/_apis/graph/groups?api-version=7.1-preview.1",
       data_selector="value",
    ):
       for group in group_page:
           get_group_identities(ctx,group["principalName"],"expandedDown")

    for users in ctx.graph_client.paginate(
        f"/{ctx.org_name}/_apis/graph/users?api-version=7.1-preview.1",
        data_selector="value",
    ):
        for user in users:
            principal_name = user["principalName"]
            #get_user_identity(ctx,user["principalName"],"none")

            yield {
                "id": user["originId"],
                "display_name": user["displayName"] if is_uuid(principal_name) else principal_name,
                "mail": user["mailAddress"],
                "org_id": ctx.org_id,
                "pat_ids" : [],
                "member_of_group_ids": get_group_ids_for_user(user),
                "managed_group_ids": [],
                "assign_group_project_ids": [],
                "managed_user_ids": [],
                "assign_user_project_ids": [],
                "accessible_project_ids": [],
                "assign_team_ids": [],
                "permission_pipeline_ids": [],
                "accessible_variable_group_ids": [],
                "linked_external_identity_ids": [],
                "permission_agent_pool_ids": [],
                "permission_env_ids": [],
                "permission_artifact_ids": [],
                "managed_extension_ids": [],
                "managed_team_ids": [],
                "permission_service_connection_ids": [],
                "permission_repo_ids": [],
            }


#TODO : Test later with an OAuth Token from EntraID
@app.resource(name="pats", parallelized=True, columns=ADOPat)
def pats(ctx: SourceContext):
    for pats_page in ctx.graph_client.paginate(
        f"/{ctx.org_name}/_apis/tokens/pats?api-version=7.2-preview.1",
        data_selector="value",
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
    groups = []
    for group_page in ctx.graph_client.paginate(
        f"/{ctx.org_name}/_apis/graph/groups?api-version=7.1-preview.1",
        data_selector="value",
    ):
        for group in group_page:
            groups.append(group)
            get_group_identities(ctx,group["principalName"],"expandedDown")
        
    for group in groups:
        yield {
            "id": group["originId"],
            "display_name": group["principalName"],
            "description": group["description"],
            "org_id": ctx.org_id,
            "member_of_group_ids": get_group_ids_for_group(group),
            "managed_group_ids": [],
            "assign_group_project_ids": [],
            "managed_user_ids": [],
            "assign_user_project_ids": [],
            "accessible_project_ids": [],
            "assign_team_ids": [],
            "permission_pipeline_ids": [],
            "accessible_variable_group_ids": [],
            "permission_agent_pool_ids": [],
            "permission_env_ids": [],
            "permission_artifact_ids": [],
            "managed_extension_ids": [],
            "managed_team_ids": [],
            "permission_service_connection_ids": [],
            "permission_repo_ids": [],
        }


@app.resource(name="projects", parallelized=True, columns=ADOProject)
def projects(ctx: SourceContext):
    for project_page in ctx.client.paginate(
        f"/{ctx.org_name}/_apis/projects?api-version=7.1",
        data_selector="value",
    ):
        for project in project_page:
            yield {
                "id": project["id"],
                "name": project["name"],
                "description": project["url"],
                "visibility": project["visibility"],
                "org_id": ctx.org_id,
                "pipeline_ids": [],
                "team_ids": [],
                "artifact_ids": [],
                "repo_ids": [],
                "env_ids": [],
                "user_ids": [],
                "group_ids": [],
                "variable_group_ids": [],
                "service_connection_ids": [],
                "xaml_build_service_ids": [],
                "service_hook_ids": [],
            }


@app.resource(name="pipelines", parallelized=True, columns=ADOPipeline)
def pipelines(ctx: SourceContext):
    project_ids = []
    
    for project_page in ctx.client.paginate(
        f"/{ctx.org_name}/_apis/projects?api-version=7.1",
        data_selector="value",
    ):
        for project in project_page:
            project_ids.append(project["id"])

    for project_id in project_ids:    
        for pipeline_page in ctx.client.paginate(
            f"{ctx.org_name}/{project_id}/_apis/build/definitions?api-version=7.1",
            data_selector="value",
        ):
            for pipeline in pipeline_page:
                yield {
                    "id": str(pipeline["id"]),
                    "name": pipeline["name"],
                    "folder": pipeline.get("web"),
                    "project_id": project_id,
                    "org_id": ctx.org_id,
                    "variable_group_ids": [],
                    "repo_ids": [],
                    "agent_pool_ids": [],
                    "service_connection_ids": [],
                    "env_ids": [],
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


@app.source(name="azure_devops", max_table_nesting=0)
def source(
    org_name: str = dlt.config.value,
    token: str = dlt.secrets.value,
):
    base_url = "https://dev.azure.com/"
    graph_base_url = "https://vssps.dev.azure.com/"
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
        org_name=org_name,
        org_id=BaseNode.guid("azure_devops", org_name)
    )
    return (
        organizations(ctx),
        users(ctx),
        #pats(ctx),
        groups(ctx),
        #projects(ctx),
        #pipelines(ctx),
        #agent_pools(ctx)
    )
