import os
import sys
from manage_namespaces import get_security_namespace

from util import generate_node_id
from debugging import info_json,info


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
            info(f"fetch_agent_pools {ctx.org_name}: HTTP {status}")
        info(e)
    
    return {"nbr_agent_pools" : nbr_ap}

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
#
                ctx.agents.append(agent)
        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                info(f"fetch_agents for agent pool {ap.get("name")}: HTTP {status}")
            info(e)
    
    return {"nbr_agents" : nbr_agents}


