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
from openhound_azure_devops.models.agent_pool import ADOAgentPool
from openhound_azure_devops.models.variable_group import ADOVariableGroup
from openhound_azure_devops.models.service_principal import ADOServicePrincipal
from openhound_azure_devops.models.service_connection import ADOServiceConnection
from openhound_azure_devops.models.team import ADOTeam
from openhound_azure_devops.utils.manage_users import *
from openhound_azure_devops.utils.manage_groups import *
from openhound_azure_devops.utils.manage_projects import *
from openhound_azure_devops.utils.manage_namespaces import *
from openhound_azure_devops.utils.manage_pipelines import *
from openhound_azure_devops.utils.manage_group_rules import *
from openhound_azure_devops.utils.manage_variable_groups import *
from openhound_azure_devops.utils.manage_orgs import *
from openhound_azure_devops.utils.manage_teams import *
from openhound_azure_devops.utils.manage_agent_pools import *
from openhound_azure_devops.utils.manage_service_connections import *
from openhound_azure_devops.utils.debugging import info_json
from openhound_azure_devops.utils.util import *


#NOTE: The results are returned in pages, it could result in requiring a continuation token to retrieve the next set, got it from the doc


@dataclass
class SourceContext:
    client: RESTClient
    graph_client: RESTClient
    user_management_client : RESTClient
    org_management_client : RESTClient
    orgs: list
    users: list
    sps: list
    scs: list
    groups: list
    group_rules: list
    teams: list
    projects: list
    pipelines: dict
    var_groups: dict
    namespaces: list
    #agent_pools: list
    project_permissions: dict
    group_permissions: dict
    org_permissions: dict
    pipeline_permissions: dict
    vg_permissions: dict


def fetch(ctx: SourceContext, org_name: str):
    fetch_orgs(ctx, org_name)
    
    for org in ctx.orgs:
        ctx.org_name = org["AccountName"]
        ctx.org_id = org["node_id"]
        
        fetch_users(ctx)
        fetch_service_principals(ctx)
        fetch_groups(ctx)
        fetch_group_rules(ctx)
        fetch_teams(ctx)
        fetch_projects(ctx)
        fetch_pipelines(ctx)
        #fetch_agent_pools(ctx)
        fetch_variable_groups(ctx)
        fetch_service_connections(ctx)
        fetch_security_namespaces(ctx)
        fetch_org_permissions(ctx)
        fetch_project_permissions(ctx)     
        fetch_group_permissions(ctx)
        fetch_pipeline_permissions(ctx)
        fetch_vg_permissions(ctx)
        fetch_sc_permissions(ctx)


@app.resource(name="organizations", parallelized=False, columns=ADOOrg)
def get_organizations(ctx: SourceContext):
    for org in ctx.orgs:
        yield {
            "id": org["node_id"],
            "account_id" : org["AccountId"],
            "name": org["AccountName"]
        }


@app.resource(name="users", parallelized=True, columns=ADOUser)
def get_users(ctx: SourceContext):
    for user in ctx.users:
        principal_name = user["principalName"]
        identity = user["identity"]
        
        yield {
            "id": user["node_id"],
            "org_id": user["org_id"],
            "subject_kind" : user["subjectKind"],
            "principal_name" : user["principalName"],
            "display_name": user["displayName"] if is_uuid(principal_name) else principal_name,
            "mail": user["mailAddress"],
            "identity_descriptor" : identity["descriptor"],
            "security_descriptor": user["descriptor"],
            "org_name": user["org_name"],
            "org_permissions" : ctx.org_permissions.get(identity["descriptor"],{}),
            "group_permissions" : ctx.group_permissions.get(identity["descriptor"],{}),
            "project_permissions" : ctx.project_permissions.get(identity["descriptor"],{}),
            "pipeline_permissions" : ctx.pipeline_permissions.get(identity["descriptor"],{}),
            "vg_permissions" : ctx.vg_permissions.get(identity["descriptor"],{})
        }


@app.resource(name="service_principals", parallelized=True, columns=ADOServicePrincipal)
def get_sps(ctx: SourceContext):
    for sp in ctx.sps:
        identity = sp["identity"]
        
        yield {
            "id": sp["node_id"],
            "org_id": sp["org_id"],
            "app_id": sp["applicationId"],
            "subject_kind" : sp["subjectKind"],
            "principal_name" : sp["principalName"],
            "display_name": sp["displayName"],
            "identity_descriptor" : identity["descriptor"],
            "security_descriptor": sp["descriptor"],
            "org_name": sp["org_name"],
            "org_permissions" : ctx.org_permissions.get(identity["descriptor"],{}),
            "group_permissions" : ctx.group_permissions.get(identity["descriptor"],{}),
            "project_permissions" : ctx.project_permissions.get(identity["descriptor"],{}),
            "pipeline_permissions" : ctx.pipeline_permissions.get(identity["descriptor"],{}),
            "vg_permissions" : ctx.vg_permissions.get(identity["descriptor"],{})
        }


@app.resource(name="groups", parallelized=True, columns=ADOGroup)
def get_groups(ctx: SourceContext):
    for group in ctx.groups:
        descriptor = group["descriptor"]

        if is_team(ctx.teams,group):
            group["type"] = "TEAM"
        elif is_group_rule(ctx.group_rules,group):
            group["type"] = "GROUP_RULE"
        else:
            group["type"] = "NORMAL"

        identity = group["identity"]
        properties = identity["properties"]

        yield {
            "id": group["node_id"],
            "org_id": group["org_id"],
            "domain": properties["Domain"]["$value"],
            "group_type": group["type"],
            "special_type": properties["SpecialType"]["$value"],
            "principal_name" : group["principalName"],
            "display_name": group["displayName"],
            "description": group["description"],
            "org_name": group["org_name"],
            "identity_descriptor" : identity["descriptor"],
            "security_descriptor": descriptor,
            "sp_members_ids": get_sps_members_ids(ctx,identity),
            "user_members_ids": get_user_members_ids(ctx,identity),
            "group_members_ids": get_group_members_ids(ctx,identity),
            "org_permissions" : ctx.org_permissions.get(identity["descriptor"],{}),
            "group_permissions" : ctx.group_permissions.get(identity["descriptor"],{}),
            "project_permissions" : ctx.project_permissions.get(identity["descriptor"],{}),
            "pipeline_permissions" : ctx.pipeline_permissions.get(identity["descriptor"],{}),
            "vg_permissions" : ctx.vg_permissions.get(identity["descriptor"],{})
        }


@app.resource(name="projects", parallelized=True, columns=ADOProject)
def get_projects(ctx: SourceContext):
    for project in ctx.projects:
        project_id = project["id"]
        
        yield {
            "id": project["node_id"],
            "org_id": project["org_id"],
            "name": project["name"],
            "description": project["url"],
            "visibility": project["visibility"],
            "org_name": project["org_name"],
            "pipeline_ids": get_pipelines_for_project(ctx.pipelines.get(project_id,[])),
            "var_groups_ids": get_var_groups_for_project(ctx.var_groups.get(project_id,[]))
        }


@app.resource(name="pipelines", parallelized=True, columns=ADOPipeline)
def get_pipelines(ctx: SourceContext):
    for pipeline_list in ctx.pipelines.values():
        for pipeline in pipeline_list:
            yield {
                "id": pipeline["node_id"],
                "name": pipeline["name"],
                "folder": pipeline.get("url"),
                "org_name": pipeline["org_name"],
                "pipeline_type": pipeline["type"],
                "queueStatus": pipeline["queueStatus"],
                "created_date": pipeline["createdDate"],
                "agent_pool_names": []
            }


@app.resource(name="agent_pools", parallelized=True, columns=ADOAgentPool)
def get_agent_pools(ctx: SourceContext):
    for agent_pool in ctx.agent_pools:
        info_json(agent_pool)
        yield {
            "id": agent_pool["node_id"],
            "org_name": agent_pool["org_name"],
            "name": agent_pool["name"],
            "pool_type": agent_pool["poolType"],
            "isHosted" : agent_pool["isHosted"],
            "isLegacy" : agent_pool["isLegacy"],
            "size": str(agent_pool["size"]),
            "agent_ids": [],
        }


@app.resource(name="variable_groups", parallelized=True, columns=ADOVariableGroup)
def get_var_groups(ctx: SourceContext):
    for var_group_list in ctx.var_groups.values():
        for var_group in var_group_list:
            yield {
                "id": var_group["node_id"],
                "name": var_group["name"],
                "org_name": var_group["org_name"],
                "description": var_group["description"],
                "created_on": var_group["createdOn"],
                "modified_on" : var_group["modifiedOn"],
                #"variables" : var_group["variables"],
                "variable_type": var_group["type"]
            }


@app.resource(name="service_connections", parallelized=True, columns=ADOServiceConnection)
def get_service_connections(ctx: SourceContext):
    for sc in ctx.scs:
        sp_id = ""
        auth = sc["authorization"]
        auth_scheme = auth["scheme"]

        if auth_scheme == "WorkloadIdentityFederation":
            sp_id = auth["parameters"]["ServicePrincipalId"]
        
        yield {
            "id": sc["node_id"],
            "name": sc["name"],
            "sc_type": sc["type"],
            "org_name": sc["org_name"],
            "auth_scheme": auth_scheme,
            "creation_date" : sc["creationDate"],
            "is_disabled" : str(sc["isDisabled"]),
            "sp_id" : sp_id,
            "project_ids" : get_list_project_ids(ctx.projects,sc["serviceEndpointProjectReferences"]),
        }


@app.source(name="azure_devops", max_table_nesting=0)
def source(
    token: str = dlt.secrets.value,
    org_name: str = dlt.secrets.value
):
    base_url = "https://dev.azure.com/"
    graph_base_url = "https://vssps.dev.azure.com/"
    user_management_url = "https://vsaex.dev.azure.com/"
    org_management_url = "https://app.vssps.visualstudio.com/"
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
        org_management_client=RESTClient(
            base_url=org_management_url,
            headers={"Authorization": auth_header},
        ),
        orgs=[],
        users= [],
        sps=[],
        scs=[],
        groups= [],
        teams= [],
        projects= [],
        pipelines= {},
        var_groups= {},
        namespaces= [],
        group_rules=[],
        #agent_pools=[],
        project_permissions= {},
        group_permissions= {},
        org_permissions= {},
        pipeline_permissions={},
        vg_permissions={}
    )
    
    fetch(ctx, org_name)

    return (
        get_organizations(ctx),
        get_users(ctx),
        get_sps(ctx),
        get_groups(ctx),
        get_projects(ctx),
        get_pipelines(ctx),
        get_var_groups(ctx),
        get_service_connections(ctx),
        #get_agent_pools(ctx)
    )
