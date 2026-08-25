from openhound_azure_devops.utils.manage_namespaces import get_security_namespace

from openhound_azure_devops.utils.util import generate_node_id,decode_permissions
from openhound_azure_devops.utils.debugging import info_json,info,warn
from openhound_azure_devops.kinds.edges import *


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


def convert_permissions(ctx, acl: dict, ns: dict, ap: dict):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.ap_permissions.setdefault(descriptor,{})[ap.get("node_id")] = {
            "effective_allows": effective_allows
        }


def categorize_permissions(permissions: list):
    if "Administer Permissions" in permissions:
        return [CAN_ADMINISTER]
    elif "Manage" in permissions:
        return [CAN_MANAGE]
    else:
        return [CAN_VIEW]


def fetch_ap_permissions(ctx):
    ns = get_security_namespace(ctx,"DistributedTask")

    for ap in ctx.agent_pools:
        try:
            acls = ctx.client.get(
                f"{ctx.org_name}/_apis/accesscontrollists/{ns.get("namespaceId")}"
                f"?token=AgentPools/{ap.get("id")}"
                f"&includeExtendedInfo=true").json().get("value",[])

            for acl in acls:
                convert_permissions(ctx, acl,ns, ap)
        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                warn(f"fetch_ap_permissions {ctx.org_name}/{ap.get("name")}: HTTP {status}")
            warn(e)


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


