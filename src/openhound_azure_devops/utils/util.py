import uuid

from openhound_azure_devops.kinds.edges import *

def is_uuid(val):
    try:
        uuid.UUID(str(val))
        return True
    except (ValueError, TypeError):
        return False

def generate_node_id(id, name):
    namespace = uuid.NAMESPACE_DNS
    combined_input = f"node:{id}:{name}"
    
    return str(uuid.uuid5(namespace, combined_input))

def decode_permissions(allow_bits: int, actions: list[dict]) -> list[str]:
    if not actions:
        return []
    return [a["displayName"] for a in actions if allow_bits & a["bit"]]

def map_permissions_to_edges(permission: str):
    mapping = {
        "Edit project-level information": CAN_EDIT_INFO,
        "Manage project properties": CAN_MANAGE_PROP,
        "Update project visibility": CAN_UPDATE_VISIBILITY,
        "Administer a build" : CAN_ADMINISTER_BUILD,
        "Start a build" : CAN_START_BUILD,
        "View project-level information" : CAN_VIEW_PROJECT_INFO,
        "View identity information" : CAN_VIEW_IDENTITY_INFO,
        "Edit identity information" : CAN_EDIT_IDENTITY_INFO,
        "Manage group membership" : CAN_MANAGE_GROUP_MEMBERSHIP,
        "Create identity scopes" : CAN_CREATE_IDENTITY_SCOPES,
        "View collection-level information" : CAN_VIEW_COLLECTION_INFO,
        "Edit collection-level information" : CAN_EDIT_COLLECTION_INFO,
        "Create new projects" : CAN_CREATE_PROJECTS,
        "Alter trace settings" : CAN_ALTER_TRACE,
        "Manage enterprise policies" : CAN_MANAGE_ENTERPRISE_POLICIES,
        "Manage process template" : CAN_MANAGE_PROCESS_TEMPLATE,
        "Queue Builds" : CAN_QUEUE_BUILDS,
        "Edit build pipeline" : CAN_EDIT_BUILD_DEFINITION,
        "Administer build permissions" : CAN_ADMINISTER_BUILD_PERMISSIONS,
        "Create build pipeline" : CAN_CREATE_BUILD_PIPELINE,
        "Override check-in validation by build" : CAN_BYPASS_BUILD_POLICY,
        "View library item" : CAN_VIEW_LIBRARY_ITEM,
        "View library item secrets" : CAN_VIEW_LIBRARY_ITEM_SECRETS,
        "Create library item" : CAN_CREATE_LIBRARY_ITEM,
        "Administer library item" : CAN_ADMINISTER_LIBRARY_ITEM,
        "Use library item" : CAN_USE_LIBRARY_ITEM,
        "Owner" : OWNS_LIBRARY_ITEM,
        "Read" : CAN_READ_REPO,
        "Contribute" : CAN_CONTRIBUTE,
        "Create branch" : CAN_CREATE_BRANCH,
        "Edit policies" : CAN_EDIT_BRANCH_POLICIES,
        "Remove others' locks" : CAN_REMOVE_OTHERS_LOCKS,
        "Manage permissions" : CAN_MANAGE_BRANCH_PERMISSIONS,
        "Contribute to pull requests" : CAN_CONTRIBUTE_TO_PULL_REQUEST,
        "Advanced Security: manage settings" : CAN_MANAGE_BRANCH_SETTINGS,
        "Use Service Connection" : CAN_USE_SERVICE_CONNECTION,
        "Administer Service Connection" : CAN_ADMINISTER_SERVICE_CONNECTION,
        "View Service Connection" : CAN_VIEW_SERVICE_CONNECTION,
        "Create Service Connection" : CAN_CREATE_SERVICE_CONNECTION,
        "View" : CAN_VIEW,
        "Manage" : CAN_MANAGE,
        "Administer Permissions" : CAN_ADMINISTER,
        "Use" : CAN_USE,
        "collaborator" : CAN_CONTRIBUTE,
        "administrator" : CAN_ADMINISTER,
        "reader" : CAN_READ,
        "collaborator": CAN_COLLABORATE


    }
    return mapping.get(permission,"")
    

