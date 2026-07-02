import uuid

def is_uuid(val):
    try:
        uuid.UUID(str(val))
        return True
    except (ValueError, TypeError):
        return False

def generate_uuid():
    return uuid.uuid4()