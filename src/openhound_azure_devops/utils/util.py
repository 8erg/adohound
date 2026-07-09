import uuid

from openhound_azure_devops.kinds.edges import CAN_EDIT_INFO, CAN_MANAGE_PROP, CAN_UPDATE_VISIBILITY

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
    }
    return mapping.get(permission,"")
    

