import os
import sys
from manage_namespaces import get_security_namespace

from util import generate_node_id,decode_permissions
from debugging import info_json,info,warn


def fetch_agent_pools(ctx):
    nbr_ap = 0

    try:
        agent_pools = ctx.client.get(f"/{ctx.org_name}/_apis/distributedtask/pools").json().get("value",[])
        
        for ap in agent_pools:
            ap["org_name"] = ctx.org_name
            ap["node_id"] = generate_node_id(ap.get("id"),ctx.org_name + "AP")
            nbr_ap += 1

            ctx.agent_pools.append(ap)
    except Exception as e:
        response = getattr(e, "response", None)
        if response is not None:
            status = response.status_code
            warn(f"fetch_agent_pools {ctx.org_name}: HTTP {status}")
        warn(e)
    
    return {"nbr_agent_pools" : nbr_ap}


def fetch_agent_queues(ctx):
    for project in ctx.projects:
        try:
            agent_queues = ctx.client.get(f"/{ctx.org_name}/{project.get("id")}/_apis/distributedtask/queues").json().get("value",[])

            for agent_queue in agent_queues:
                agent_queue["org_name"] = ctx.org_name
                agent_queue["node_id"] = generate_node_id(agent_queue.get("id"),ctx.org_name + "AQ")
                ctx.agent_queues.append(agent_queue)
        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                warn(f"fetch_agent_queues {ctx.org_name}: HTTP {status}")
            warn(e)


def convert_permissions(ctx, acl: dict, ns: dict, ap: dict):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.ap_permissions.setdefault(descriptor,{})[ap.get("node_id")] = {
            "effective_allows": effective_allows
        }


def fetch_ap_permissions(ctx):
    nbr_perm = 0
    ns = get_security_namespace(ctx,"DistributedTask")

    for ap in ctx.agent_pools:
        #TODO add permissions at project-level on ap or just take org-permissions since they overwrite those at the project level
        try:
            acls = ctx.client.get(
                f"{ctx.org_name}/_apis/accesscontrollists/{ns.get("namespaceId")}"
                f"?token=AgentPools/{ap.get("id")}"
                f"&includeExtendedInfo=true").json().get("value",[])

            for acl in acls:
                convert_permissions(ctx, acl,ns, ap)
                nbr_perm += 1
        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                warn(f"fetch_ap_permissions {ctx.org_name}/{ap.get("name")}: HTTP {status}")
            warn(e)

    return {"nbr_ap_permissions" : nbr_perm}


def fetch_agents(ctx):
    nbr_agents = 0

    for ap in ctx.agent_pools:
        try:
            agents = ctx.client.get(
                f"/{ctx.org_name}/_apis/distributedtask/pools/{ap.get("id")}/agents"
                f"?includeAssignedRequest=true"
                f"&includeCapabilities=true"
                f"&includeLastCompletedRequest=true"
                ).json().get("value",[])

            for agent in agents:
                agent["org_name"] = ctx.org_name
                agent["ap_id"] = ap.get("id")
                agent["node_id"] = generate_node_id(agent.get("id"),ctx.org_name + "AGENT")
                nbr_agents += 1

                ctx.agents.append(agent)
        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                info(f"fetch_agents for agent pool {ap.get("name")}: HTTP {status}")
            info(e)
    
    return {"nbr_agents" : nbr_agents}


