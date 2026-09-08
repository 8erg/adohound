from debugging import info_json,info,warn
from manage_namespaces import get_security_namespace
from util import generate_node_id, decode_permissions


def fetch_pipeline_artifacts(ctx):
    pass

#TODO add threading
def fetch_feeds(ctx):
    nbr_feeds = 0

    try:
        feeds = ctx.artifact_management_client.get(f"/{ctx.org_name}/_apis/packaging/feeds").json().get("value",[])
        
        for feed in feeds:
            feed["node_id"] = generate_node_id(feed.get("id"), ctx.org_name + "FEED")
            feed["org_name"] = ctx.org_name

            ctx.feeds.append(feed)
            info_json(feed)

            nbr_feeds += 1
            
    except Exception as e:
        response = getattr(e, "response", None)
        if response is not None:
            status = response.status_code
            warn(f"fetch_feeds at org-level {ctx.org_name}: HTTP {status}")
        warn(e)

    return {"nbr_feeds" : nbr_feeds}


def fetch_feeds_artifacts(ctx):
    nbr_artifacts = 0

    for feed in ctx.feeds:
        try:
            artifacts = ctx.artifact_management_client.get(
                f"/{ctx.org_name}/{feed.get("project",{}).get("id","")}/_apis/packaging/feeds/{feed.get("id")}/packages"
                f"?includeUrls=false"
                ).json().get("value",[])
            
            for artifact in artifacts:
                artifact["node_id"] = generate_node_id(artifact.get("id"), ctx.org_name + "ARTIFACT")
                artifact["org_name"] = ctx.org_name
                artifact["feed_id"] = feed.get("node_id")
               # info_json(artifact)

                ctx.artifacts.append(artifact)
                nbr_artifacts += 1
                
        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                warn(f"fetch_artifacts_feeds  {ctx.org_name}/{feed.get("id")}: HTTP {status}")
            warn(e)

    return {"nbr_artifacts" : nbr_artifacts}

#def fetch_feeds_permissions(ctx):
#
#    for feed in ctx.feeds:
#        try:
#            permissions = ctx.artifact_management_client.get(
#                f"/{ctx.org_name}/_apis/packaging/Feeds/{feed.get("id")}/permissions"
#            ).json().get("value",[])
#
#            info(f"FEED NAME : {feed.get("name")}")
#            for permission in permissions:
#                info_json(permission)
#                
#        except Exception as e:
#            response = getattr(e, "response", None)
#            if response is not None:
#                status = response.status_code
#                warn(f"fetch_feeds_permissions for {ctx.org_name}/{feed.get("id")}: HTTP {status}")
#            warn(e)


def convert_permissions(ctx, acl: dict, ns: dict, project_id: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.project_permissions.setdefault(descriptor,{})[project_id] = {
            "effective_allows": effective_allows
        }


def fetch_feeds_permissions(ctx):
    ns = get_security_namespace(ctx,"Feeds")

    #try:
    #    acls = ctx.client.get(
    #        f"{ctx.org_name}/_apis/accesscontrollists/{ns.get("namespaceId")}"
    #        f"&includeExtendedInfo=true"
    #        ).json()
#
    #    info_json(acls)
#
    #    for acl in acls:
    #        info_json(acl)
    #        #convert_permissions(ctx, acl,ns, sc)
    #except Exception as e:
    #    response = getattr(e, "response", None)
    #    if response is not None:
    #        status = response.status_code
    #        warn(f"fetch_feeds_permissions {ctx.org_name}: HTTP {status}")
    #    warn(e)
