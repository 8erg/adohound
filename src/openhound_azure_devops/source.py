from dataclasses import dataclass

import base64

import os
import sys
import dlt
import urllib.parse
import concurrent.futures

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
from openhound_azure_devops.utils.debugging import info_json, spinner
from openhound_azure_devops.utils.util import *


#NOTE: The results are returned in pages, it could result in requiring a continuation token to retrieve the next set, got it from the doc

STATS = {
    "nbr_ns" : 0,
    "nbr_orgs" : 0,
    "nbr_users" : 0,
    "nbr_sp" : 0,
    "nbr_groups" : 0,
    "nbr_projects" : 0,
    "nbr_pipelines" : 0,
    "nbr_agent_pools" : 0,
    "nbr_variable_groups" : 0,
    "nbr_service_connection" : 0,
    "nbr_org_permissions" : 0,
    "nbr_project_permissions" : 0,
    "nbr_group_permissions" : 0,
    "nbr_pipeline_permissions" : 0,
    "nbr_vg_permissions" : 0
}


def _print_stats():
    width = 30
    print("\n" + "=" * 52)
    print("  COLLECTION STATS".center(52))
    print("=" * 52)
    print(f"  {'Organizations':.<{width}} {STATS['nbr_orgs']:>6}")
    print(f"  {'Namespaces':.<{width}} {STATS['nbr_ns']:>6}")
    print(f"  {'Users':.<{width}} {STATS['nbr_users']:>6}")
    print(f"  {'Service Principals':.<{width}} {STATS['nbr_sp']:>6}")
    print(f"  {'Groups':.<{width}} {STATS['nbr_groups']:>6}")
    print(f"  {'Projects':.<{width}} {STATS['nbr_projects']:>6}")
    print(f"  {'Pipelines':.<{width}} {STATS['nbr_pipelines']:>6}")
    print(f"  {'Agent Pools':.<{width}} {STATS['nbr_agent_pools']:>6}")
    print(f"  {'Variable Groups':.<{width}} {STATS['nbr_variable_groups']:>6}")
    print(f"  {'Service Connections':.<{width}} {STATS['nbr_service_connection']:>6}")
    print("-" * 52)
    print(f"  {'Org Permissions':.<{width}} {STATS['nbr_org_permissions']:>6}")
    print(f"  {'Project Permissions':.<{width}} {STATS['nbr_project_permissions']:>6}")
    print(f"  {'Group Permissions':.<{width}} {STATS['nbr_group_permissions']:>6}")
    print(f"  {'Pipeline Permissions':.<{width}} {STATS['nbr_pipeline_permissions']:>6}")
    print(f"  {'Variable Group Permissions':.<{width}} {STATS['nbr_vg_permissions']:>6}")
    total = sum(STATS.values())
    print("=" * 52)
    print(f"  {'TOTAL':.<{width}} {total:>6}")
    print("=" * 52 + "\n")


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
    org_name: str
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


def fetch(ctx: SourceContext):
    with spinner("[+] Fetching orgs..."):
        STATS["nbr_orgs"] = fetch_orgs(ctx)
    with spinner("[+] Fetching namespaces..."):
        STATS["nbr_ns"] = fetch_security_namespaces(ctx)

    for org in ctx.orgs:
        ctx.org_name = org["AccountName"]

    with spinner("[+] Fetching users..."):
        STATS["nbr_users"] = fetch_users(ctx)
    with spinner("[+] Fetching service principals..."):
        STATS["nbr_sp"] = fetch_service_principals(ctx)
    with spinner("[+] Fetching groups..."):
        STATS["nbr_groups"] = fetch_groups(ctx)
    with spinner("[+] Fetching projects..."):
        STATS["nbr_projects"] = fetch_projects(ctx)
    with spinner("[+] Fetching pipelines..."):
        STATS["nbr_pipelines"] = fetch_pipelines(ctx)
    with spinner("[+] Fetching variable groups..."):
        STATS["nbr_variable_groups"] = fetch_variable_groups(ctx)
    with spinner("[+] Fetching service connections..."):
        STATS["nbr_service_connection"] = fetch_service_connections(ctx)
    with spinner("[+] Fetching org permissions..."):
        STATS["nbr_org_permissions"] = fetch_org_permissions(ctx)
    with spinner("[+] Fetching project permissions..."):
        STATS["nbr_project_permissions"] = fetch_project_permissions(ctx)
    with spinner("[+] Fetching group permissions..."):
        STATS["nbr_group_permissions"] = fetch_group_permissions(ctx)
    with spinner("[+] Fetching pipeline permissions..."):
        STATS["nbr_pipeline_permissions"] = fetch_pipeline_permissions(ctx)
    with spinner("[+] Fetching variable group permissions..."):
        STATS["nbr_vg_permissions"] = fetch_vg_permissions(ctx)


@app.resource(name="organizations", parallelized=False, columns=ADOOrg)
def get_organizations(ctx: SourceContext):
    for org in ctx.orgs:
        yield {
            "id": org.get("node_id"),
            "account_id" : org.get("AccountId"),
            "name": org.get("AccountName")
        }


@app.resource(name="users", parallelized=True, columns=ADOUser)
def get_users(ctx: SourceContext):
    for user in ctx.users:
        principal_name = user.get("principalName")
        identity = user.get("identity")
        
        yield {
            "id": user.get("node_id"),
            "subject_kind" : user.get("subjectKind", ""),
            "principal_name" : principal_name,
            "display_name": user.get("displayName",""),
            "mail": user.get("mailAddress", ""),
            "identity_descriptor" : identity.get("descriptor"),
            "security_descriptor": user.get("descriptor"),
            "org_name": user.get("org_name"),
            "org_permissions" : ctx.org_permissions.get(identity.get("descriptor"),{}),
            "group_permissions" : ctx.group_permissions.get(identity.get("descriptor"),{}),
            "project_permissions" : ctx.project_permissions.get(identity.get("descriptor"),{}),
            "pipeline_permissions" : ctx.pipeline_permissions.get(identity.get("descriptor"),{}),
            "vg_permissions" : ctx.vg_permissions.get(identity.get("descriptor"),{})
        }


@app.resource(name="service_principals", parallelized=True, columns=ADOServicePrincipal)
def get_sps(ctx: SourceContext):
    for sp in ctx.sps:
        identity = sp.get("identity")
        
        yield {
            "id": sp.get("node_id"),
            "app_id": sp.get("applicationId",""),
            "subject_kind" : sp.get("subjectKind",""),
            "principal_name" : sp.get("principalName"),
            "display_name": sp.get("displayName",""),
            "identity_descriptor" : identity.get("descriptor"),
            "security_descriptor": sp.get("descriptor"),
            "org_name": sp.get("org_name"),
            "org_permissions" : ctx.org_permissions.get(identity.get("descriptor"),{}),
            "group_permissions" : ctx.group_permissions.get(identity.get("descriptor"),{}),
            "project_permissions" : ctx.project_permissions.get(identity.get("descriptor"),{}),
            "pipeline_permissions" : ctx.pipeline_permissions.get(identity.get("descriptor"),{}),
            "vg_permissions" : ctx.vg_permissions.get(identity.get("descriptor"),{})
        }


@app.resource(name="groups", parallelized=True, columns=ADOGroup)
def get_groups(ctx: SourceContext):
    fetch_group_rules(ctx)
    fetch_teams(ctx)
    
    for group in ctx.groups:
        if is_team(ctx.teams,group):
            group["type"] = "TEAM"
        elif is_group_rule(ctx.group_rules,group):
            group["type"] = "GROUP_RULE"
        else:
            group["type"] = "NORMAL"

        identity = group.get("identity")
        properties = identity.get("properties")

        yield {
            "id": group.get("node_id"),
            "domain": properties.get("Domain","").get("$value",""),
            "group_type": group.get("type",""),
            "special_type": properties.get("SpecialType","").get("$value",""),
            "principal_name" : group.get("principalName"),
            "display_name": group.get("displayName",""),
            "description": group.get("description",""),
            "org_name": group.get("org_name"),
            "identity_descriptor" : identity.get("descriptor"),
            "security_descriptor": group.get("descriptor"),
            "sp_members_ids": get_sps_members_ids(ctx,identity),
            "user_members_ids": get_user_members_ids(ctx,identity),
            "group_members_ids": get_group_members_ids(ctx,identity),
            "org_permissions" : ctx.org_permissions.get(identity.get("descriptor"),{}),
            "group_permissions" : ctx.group_permissions.get(identity.get("descriptor"),{}),
            "project_permissions" : ctx.project_permissions.get(identity.get("descriptor"),{}),
            "pipeline_permissions" : ctx.pipeline_permissions.get(identity.get("descriptor"),{}),
            "vg_permissions" : ctx.vg_permissions.get(identity.get("descriptor"),{})
        }


@app.resource(name="projects", parallelized=True, columns=ADOProject)
def get_projects(ctx: SourceContext):
    for project in ctx.projects:
        project_id = project.get("id")
        
        yield {
            "id": project.get("node_id"),
            "name": project.get("name"),
            "description": project.get("url"),
            "visibility": project.get("visibility"),
            "org_name": project.get("org_name"),
            "pipeline_ids": get_pipelines_for_project(ctx.pipelines.get(project_id,[])),
            "var_groups_ids": get_var_groups_for_project(ctx.var_groups.get(project_id,[]))
        }


@app.resource(name="pipelines", parallelized=True, columns=ADOPipeline)
def get_pipelines(ctx: SourceContext):
    for pipeline_list in ctx.pipelines.values():
        for pipeline in pipeline_list:
            yield {
                "id": pipeline.get("node_id"),
                "name": pipeline.get("name"),
                "folder": pipeline.get("url"),
                "org_name": pipeline.get("org_name"),
                "pipeline_type": pipeline.get("type",""),
                "queueStatus": pipeline.get("queueStatus", ""),
                "created_date": pipeline.get("createdDate"),
                "agent_pool_names": []
            }


@app.resource(name="agent_pools", parallelized=True, columns=ADOAgentPool)
def get_agent_pools(ctx: SourceContext):
    for agent_pool in ctx.agent_pools:
        info_json(agent_pool)
        yield {
            "id": agent_pool.get("node_id"),
            "org_name": agent_pool.get("org_name"),
            "name": agent_pool.get("name"),
            "pool_type": agent_pool.get("poolType",""),
            "isHosted" : agent_pool.get("isHosted",""),
            "isLegacy" : agent_pool.get("isLegacy",""),
            "size": str(agent_pool.get("size","")),
            "agent_ids": [],
        }


@app.resource(name="variable_groups", parallelized=True, max_table_nesting=1,columns=ADOVariableGroup)
def get_var_groups(ctx: SourceContext):
    for var_group_list in ctx.var_groups.values():
        for var_group in var_group_list:
            yield {
                "id": var_group.get("node_id"),
                "name": var_group.get("name"),
                "org_name": var_group.get("org_name"),
                "description": var_group.get("description",""),
                "created_on": var_group.get("createdOn"),
                "modified_on" : var_group.get("modifiedOn",""),
                "variables" : var_group.get("variables"),
                "variable_type": var_group.get("type","")
            }


@app.resource(name="service_connections", parallelized=True, columns=ADOServiceConnection)
def get_service_connections(ctx: SourceContext):
    for sc in ctx.scs:
        sp_id = ""
        auth = sc.get("authorization")
        auth_scheme = auth.get("scheme")

        if auth_scheme == "WorkloadIdentityFederation":
            sp_id = auth.get("parameters").get("ServicePrincipalId")
        
        yield {
            "id": sc.get("node_id"),
            "name": sc.get("name"),
            "sc_type": sc.get("type",""),
            "org_name": sc.get("org_name"),
            "auth_scheme": auth_scheme,
            "creation_date" : sc.get("creationDate"),
            "is_disabled" : str(sc.get("isDisabled")),
            "sp_id" : sp_id,
            "project_ids" : get_list_project_ids(ctx.projects,sc.get("serviceEndpointProjectReferences",[])),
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
        org_name=org_name,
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
    
    fetch(ctx)

    _print_stats()

    return (
        get_organizations(ctx),
        get_users(ctx),
        get_groups(ctx),
        get_sps(ctx),
        get_projects(ctx),
        get_pipelines(ctx),
        get_var_groups(ctx),
        get_service_connections(ctx),
        #get_agent_pools(ctx)
    )
