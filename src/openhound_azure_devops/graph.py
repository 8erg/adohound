from dataclasses import dataclass, field

from openhound.core.models.entries_dataclass import EdgeProperties
from openhound.core.models.entries_dataclass import Node as BaseNode
from openhound.core.models.entries_dataclass import NodeProperties as BaseProperties


@dataclass
class ADONodeProperties(BaseProperties):
    """Base properties for all Azure DevOps nodes.

    Attributes:
        node_id: The Azure DevOps native unique identifier for the resource.
        org_id: The parent organization GUID.
        org_name: The parent organization name.
    """
    org_id: str
    node_id: str
    org_name: str


@dataclass
class ADONode(BaseNode):
    properties: ADONodeProperties
    kinds: list[str]
    id: str = field(init=False, default="")

    def __post_init__(self):
        self.id = self.properties.node_id


@dataclass
class ADOEdgeProperties(EdgeProperties):
    """Extends EdgeProperties with optional composition query and reason.

    Attributes:
        traversable: Whether the edge is traversable in BloodHound (default True).
        query_composition: A description of how the edge was composed.
        reason: The reason or justification for the relationship.
    """
    traversable: bool = field(default=True, kw_only=True)
    query_composition: str | None = None
    reason: str | None = None