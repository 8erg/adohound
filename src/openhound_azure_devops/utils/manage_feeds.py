from debugging import info_json,info,warn
from manage_namespaces import get_security_namespace
from util import generate_node_id, decode_permissions


def fetch_pipeline_artifacts(ctx):
    pass

def fetch_feeds(ctx):
    nbr_feeds = 0

    try:
        feeds = ctx.artifact_management_client.get(f"/{ctx.org_name}/_apis/packaging/feeds").json().get("value",[])
        
        for feed in feeds:
            feed["node_id"] = generate_node_id(feed.get("id"), ctx.org_name + "FEED")
            feed["org_name"] = ctx.org_name

            ctx.feeds.append(feed)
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

def fetch_feeds_permissions_at_project_level(ctx):
    for feed in ctx.feeds:
        project = feed.get("project",{})

        if project:
            try:
                permissions = ctx.artifact_management_client.get(
                    f"/{ctx.org_name}/{project.get("id")}/_apis/packaging/Feeds/{feed.get("id")}/permissions"
                ).json().get("value",[])
                for permission in permissions:
                    convert_permissions(ctx,permission,feed.get("id") )

            except Exception as e:
                response = getattr(e, "response", None)
                if response is not None:
                    status = response.status_code
                    warn(f"fetch_feeds_permissions for {ctx.org_name}/{feed.get("id")}: HTTP {status}")
                warn(e)


def fetch_feeds_permissions_at_org_level(ctx):
    for feed in ctx.feeds:
        project = feed.get("project",{})

        if not project:
            info(f"FEED NAME : {feed.get("name")}")
            try:
                permissions = ctx.artifact_management_client.get(
                    f"/{ctx.org_name}/_apis/packaging/Feeds/{feed.get("id")}/permissions"
                ).json().get("value",[])
                for permission in permissions:
                    convert_permissions(ctx,permission,feed.get("id"))

            except Exception as e:
                response = getattr(e, "response", None)
                if response is not None:
                    status = response.status_code
                    warn(f"fetch_feeds_permissions for {ctx.org_name}/{feed.get("id")}: HTTP {status}")
                warn(e)
    info_json(ctx.feeds_permissions)


def convert_permissions(ctx, permission: dict, feed_id: str):
    role = permission.get("role")

    if role != "none":
        ctx.feeds_permissions.setdefault(permission.get("identityDescriptor"),{})[feed_id] = {
            "role": role
        }

