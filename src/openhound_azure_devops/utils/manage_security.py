import os
import sys
from manage_user_relations import get_user_identity_by_descriptor

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from debugging import info_json, info


def get_security_namespaces_list(ctx: SourceContext):
    for namespaces in ctx.client.paginate(
        f"/{ctx.org_name}/_apis/securitynamespaces?api-version=7.1",
        data_selector="value"
    ):
        for ns in namespaces:
            ctx.namespaces.append(ns)

def get_security_namespace(ctx: SourceContext, name: str):
    for ns in ctx.namespaces:
        if ns["name"] == name:
            return ns

def decode_permissions(allow_bits: int, actions: list[dict]) -> list[str]:
    if not actions:
        return []
    return [a["displayName"] for a in actions if allow_bits & a["bit"]]

def filter_permissions(ctx: SourceContext, acl: dict, ns: {}, project_id: str):
    users_project_permissions = {}
    groups_project_permissions = {}

    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        identity = get_user_identity_by_descriptor(ctx,descriptor)[0]
        identity_type = identity["properties"]["SchemaClassName"]["$value"]

        if identity_type == "User":
            ctx.users_project_permissions.setdefault(identity["id"],{})[project_id] = {
                "effective_allows": effective_allows
            }
        else:
            ctx.groups_project_permissions.setdefault(identity["id"],{})[project_id] = {
                "effective_allows": effective_allows
            }


def get_project_permissions(ctx: SourceContext):
    project_ns = get_security_namespace(ctx,"Project")

    for project in ctx.projects:
        project_id = project["id"]
        project_name = project["name"]
        token = f"$PROJECT:vstfs:///Classification/TeamProject/{project_id}"

        info(f"\n--- Project: {project_name} ({project_id}) ---")

        for acls in ctx.client.paginate(
            f"{ctx.org_name}/_apis/accesscontrollists/{project_ns["namespaceId"]}"
            f"?token={token}&includeExtendedInfo=true&api-version=7.1"
        ):
            for acl in acls:
                filter_permissions(ctx, acl,project_ns, project_id)