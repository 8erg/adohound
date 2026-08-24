from manage_namespaces import get_security_namespace

from util import generate_node_id,decode_permissions
from debugging import info_json,info,warn


def convert_permissions(ctx, acl: dict, ns: dict, aq: dict):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.aq_permissions.setdefault(descriptor,{})[aq.get("node_id")] = {
            "effective_allows": effective_allows
        }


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


def fetch_aq_permissions(ctx):
    ns = get_security_namespace(ctx,"DistributedTask")

    for aq in ctx.agent_queues:
        try:
            acls = ctx.client.get(
                f"{ctx.org_name}/_apis/accesscontrollists/{ns.get("namespaceId")}"
                f"?token=AgentQueues/{aq.get("projectId")}/{aq.get("id")}"
                f"&includeExtendedInfo=true").json().get("value",[])

            for acl in acls:
                convert_permissions(ctx, acl,ns, aq)
        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                warn(f"fetch_aq_permissions {ctx.org_name}/{aq.get("name")}: HTTP {status}")
            warn(e)