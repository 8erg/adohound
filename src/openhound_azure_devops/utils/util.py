import uuid
import hashlib

def is_uuid(val):
    try:
        uuid.UUID(str(val))
        return True
    except (ValueError, TypeError):
        return False

def generate_uuid():
    return uuid.uuid4()

def generate_node_id(id, name):
    namespace = uuid.NAMESPACE_DNS
    combined_input = f"node:{id}:{name}"
    
    return str(uuid.uuid5(namespace, combined_input))


def map_permissions_to_edges(permission: str):
    mapping = {
        "Edit project-level information":  CAN_EDIT_INFO,
        "Manage project properties":      CAN_MANAGE_PROP,
        "Update project visibility":      CAN_UPDATE_VISIBILITY,
    }
    return mapping.get(permission)
    

