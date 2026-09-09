from dataclasses import dataclass

import base64

import dlt

from dlt.sources.rest_api import RESTClient
from openhound.core.models.entries_dataclass import Node as BaseNode


from openhound_azure_devops.main import app
from openhound_azure_devops.models.org import ADOOrg
from openhound_azure_devops.models.user import ADOUser
from openhound_azure_devops.models.repo import ADORepo
from openhound_azure_devops.models.branch import ADOBranch
from openhound_azure_devops.models.branch_policy import ADOBranchPolicy
from openhound_azure_devops.models.group import ADOGroup
from openhound_azure_devops.models.project import ADOProject
from openhound_azure_devops.models.agent import ADOAgent
from openhound_azure_devops.models.pipeline import ADOPipeline
from openhound_azure_devops.models.agent_pool import ADOAgentPool
from openhound_azure_devops.models.variable_group import ADOVariableGroup
from openhound_azure_devops.models.service_principal import ADOServicePrincipal
from openhound_azure_devops.models.service_connection import ADOServiceConnection
from openhound_azure_devops.models.agent_queue import ADOAgentQueue
from openhound_azure_devops.models.feed import ADOFeed
from openhound_azure_devops.models.artifact import ADOArtifact
from openhound_azure_devops.utils.manage_group_rules import *
from openhound_azure_devops.utils.manage_teams import *
from openhound_azure_devops.utils.manage_users  import *
from openhound_azure_devops.utils.manage_groups import *
from openhound_azure_devops.utils.manage_pipelines import *
from openhound_azure_devops.utils.manage_variable_groups import *
from openhound_azure_devops.utils.manage_agent_pools import *
from openhound_azure_devops.utils.manage_projects import *
from openhound_azure_devops.utils.debugging import info_json, warn
from openhound_azure_devops.utils.util import *
from openhound_azure_devops.utils.pool_execution import *


#NOTE: The results are returned in pages, it could result in requiring a continuation token to retrieve the next set, got it from the doc

@dataclass
class SourceContext:
    client: RESTClient
    graph_client: RESTClient
    user_management_client : RESTClient
    org_management_client : RESTClient
    artifact_management_client: RESTClient
    orgs: list
    users: list
    sps: list
    scs: list
    org_name: str
    groups: list
    group_rules: list
    teams: list
    projects: list
    repos: list
    feeds: list
    agents: list
    branches: list
    pipelines: list
    artifacts: list
    agent_queues: list
    var_groups: dict
    namespaces: list
    agent_pools: list
    branch_policies : list
    repo_permissions: dict
    sc_permissions: dict
    project_permissions: dict
    group_permissions: dict
    org_permissions: dict
    pipeline_permissions: dict
    vg_permissions: dict
    ap_permissions: dict
    aq_permissions: dict
    feeds_permissions: dict


@app.resource(name="organizations", parallelized=False, columns=ADOOrg)
def get_organizations(ctx: SourceContext):
    run_fetch_with_pool(ctx)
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
            "vg_permissions" : ctx.vg_permissions.get(identity.get("descriptor"),{}),
            "repo_permissions" : ctx.repo_permissions.get(identity.get("descriptor"),{}),
            "sc_permissions" : ctx.sc_permissions.get(identity.get("descriptor"),{}),
            "ap_permissions" : ctx.ap_permissions.get(identity.get("descriptor"),{}),
            "aq_permissions" : ctx.aq_permissions.get(identity.get("descriptor"),{}),
            "feeds_permissions" : ctx.feeds_permissions.get(identity.get("descriptor"),{})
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
            "vg_permissions" : ctx.vg_permissions.get(identity.get("descriptor"),{}),
            "repo_permissions" : ctx.repo_permissions.get(identity.get("descriptor"),{}),
            "sc_permissions" : ctx.sc_permissions.get(identity.get("descriptor"),{}),
            "ap_permissions" : ctx.ap_permissions.get(identity.get("descriptor"),{}),
            "aq_permissions" : ctx.aq_permissions.get(identity.get("descriptor"),{}),
            "feeds_permissions" : ctx.feeds_permissions.get(identity.get("descriptor"),{})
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
            "display_name": group.get("principalName",""),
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
            "vg_permissions" : ctx.vg_permissions.get(identity.get("descriptor"),{}),
            "repo_permissions" : ctx.repo_permissions.get(identity.get("descriptor"),{}),
            "sc_permissions" : ctx.sc_permissions.get(identity.get("descriptor"),{}),
            "ap_permissions" : ctx.ap_permissions.get(identity.get("descriptor"),{}),
            "aq_permissions" : ctx.aq_permissions.get(identity.get("descriptor"),{}),
            "feeds_permissions" : ctx.feeds_permissions.get(identity.get("descriptor"),{})
        }


@app.resource(name="projects", parallelized=True, columns=ADOProject)
def get_projects(ctx: SourceContext):
    for project in ctx.projects:
        project_id = project.get("id")
        
        yield {
            "id": project.get("node_id"),
            "name": project.get("name"),
            "description": project.get("url"),
            "project_id" : project_id,
            "visibility": project.get("visibility"),
            "org_name": project.get("org_name"),
            "var_groups_ids": get_var_groups_for_project(ctx.var_groups.get(project_id,[]))
        }


@app.resource(name="repos", parallelized=True, columns=ADORepo)
def get_repos(ctx: SourceContext):
    for repo in ctx.repos:
        yield {
            "id": repo.get("node_id",""),
            "name": repo.get("name",""),
            "repo_id" : repo.get("id",""),
            "is_deleted": repo.get("is_deleted"), 
            "project_id": repo.get("project_id"),
            "is_disabled" : str(repo.get("isDisabled","")),
            "is_in_maintenance" : str(repo.get("isInMaintenance",""))
        }

@app.resource(name="branches", parallelized=True, columns=ADOBranch)
def get_branches(ctx: SourceContext):
    for branch in ctx.branches:
        yield {
            "id": branch.get("node_id"),
            "repo_id": branch.get("repo_id"),
            "name": branch.get("name",""),
            "project_id" : branch.get("project_id","")
        }

@app.resource(name="branch_policies", parallelized=True, columns=ADOBranchPolicy)
def get_branch_policies(ctx: SourceContext):
    for policy in ctx.branch_policies:
        yield policy

@app.resource(name="pipelines", parallelized=True, columns=ADOPipeline)
def get_pipelines(ctx: SourceContext):
    for pipeline in ctx.pipelines:
        yield {
            "id": pipeline.get("node_id"),
            "name": pipeline.get("name"),
            "pipeline_id": str(pipeline.get("id")),
            "pipeline_type": pipeline.get("type",""),
            "queueStatus": pipeline.get("queueStatus", ""),
            "repo_id": pipeline.get("repository").get("id"),
            "project_id" : pipeline.get("project").get("id"),
            "trigger_branch_names" : pipeline.get("trigger_branch_name",[])
        }


@app.resource(name="agent_pools", parallelized=True, columns=ADOAgentPool)
def get_agent_pools(ctx: SourceContext):
    for agent_pool in ctx.agent_pools:
        yield {
            "id": agent_pool.get("node_id"),
            "ap_id" : str(agent_pool.get("id")),
            "name": agent_pool.get("name"),
            "org_name": agent_pool.get("org_name"),
            "pool_type": agent_pool.get("poolType",""),
            "is_hosted" : str(agent_pool.get("isHosted","")),
            "is_legacy" : str(agent_pool.get("isLegacy","")),
            "size": str(agent_pool.get("size","")),
        }

@app.resource(name="agent_queues", parallelized=True, columns=ADOAgentQueue)
def get_agent_queues(ctx: SourceContext):
    for agent_queue in ctx.agent_queues:
        yield {
            "id": agent_queue.get("node_id"),
            "name" : f"AGENT-QUEUE/{agent_queue.get("name")}",
            "queue_id" : str(agent_queue.get("id")),
            "project_id" : agent_queue.get("projectId"),
            "pool_id": str(agent_queue.get("pool").get("id")),
            "org_name": agent_queue.get("org_name"),
            "authorized_pipelines": agent_queue.get("authorized_pipelines",[])
        }

@app.resource(name="agents", parallelized=True, columns=ADOAgent)
def get_agents(ctx: SourceContext):
    for agent in ctx.agents:
        yield {
            "id": agent.get("node_id"),
            "name": agent.get("name"),
            "os": agent.get("osDescription"),
            "enabled": str(agent.get("enabled","")),
            "status" : str(agent.get("status","")),
            "version" : str(agent.get("version","")),
            "ap_id": str(agent.get("ap_id"))
        }


@app.resource(name="variable_groups", parallelized=True, max_table_nesting=1,columns=ADOVariableGroup)
def get_var_groups(ctx: SourceContext):
    for var_group_list in ctx.var_groups.values():
        for var_group in var_group_list:
            variables = var_group.get("variables")
            yield {
                "id": var_group.get("node_id"),
                "name": var_group.get("name"),
                "org_name": var_group.get("org_name"),
                "description": var_group.get("description",""),
                "created_on": var_group.get("createdOn"),
                "modified_on" : var_group.get("modifiedOn",""),
                "variables" : variables,
                "nbr_variables" : str(len(variables)),
                "variable_type": var_group.get("type",""),
                "authorized_pipelines": var_group.get("authorized_pipelines",[])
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
            "authorized_pipelines": sc.get("authorized_pipelines",[]),
            "project_ids" : get_list_project_ids(ctx.projects,sc.get("serviceEndpointProjectReferences",[])),
        }


@app.resource(name="feeds", parallelized=True, columns=ADOFeed)
def get_feeds(ctx: SourceContext):
    for feed in ctx.feeds:
        upstreamSources = feed.get("upstreamSources")
        feed_ids = [source.get("internalUpstreamFeedId") for source in upstreamSources if source.get("upstreamSourceType", "").lower() == "internal"]

        yield {
            "id": feed.get("node_id"),
            "name": feed.get("name"),
            "feed_id": feed.get("id"),
            "org_name": feed.get("org_name"),
            "feed_upstream_sources_ids" : feed_ids,
            "project_id" : feed.get("project",{}).get("id",""),
            "upstream_sources" : ", ".join(source.get("name") for source in upstreamSources)
        }


@app.resource(name="artifacts", parallelized=True, columns=ADOArtifact)
def get_artifacts(ctx: SourceContext):
    for artifact in ctx.artifacts:
        yield {
            "id": artifact.get("node_id"),
            "name": artifact.get("name"),
            "org_name": artifact.get("org_name"),
            "protocol_type" : artifact.get("protocolType"),
            "latest_version" : artifact.get("versions",[{}])[0].get("version","none"),
            "feed_id": artifact.get("feed_id")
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
    art_management_url = "https://feeds.dev.azure.com/"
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
        artifact_management_client=RESTClient(
            base_url=art_management_url,
            headers={"Authorization": auth_header},
        ),
        org_name=org_name,
        orgs=[],
        users=[],
        sps=[],
        scs=[],
        feeds=[],
        groups=[],
        repos=[],
        agents=[],
        branches=[],
        teams=[],
        agent_queues=[],
        projects=[],
        artifacts=[],
        pipelines=[],
        var_groups={},
        namespaces=[],
        group_rules=[],
        agent_pools=[],
        branch_policies=[],
        repo_permissions={},
        project_permissions={},
        group_permissions={},
        org_permissions={},
        pipeline_permissions={},
        vg_permissions={},
        sc_permissions={},
        ap_permissions={},
        aq_permissions={},
        feeds_permissions={}
    )
    
    return (
        get_organizations(ctx),
        get_users(ctx),
        get_groups(ctx),
        get_sps(ctx),
        get_projects(ctx),
        get_agent_pools(ctx),
        get_agents(ctx),
        get_agent_queues(ctx),
        get_repos(ctx),
        get_branches(ctx),
        get_branch_policies(ctx),
        get_pipelines(ctx),
        get_var_groups(ctx),
        get_service_connections(ctx),
        get_feeds(ctx),
        get_artifacts(ctx)
    )
