from openhound.core.asset import BaseAsset, NodeDef

from dataclasses import dataclass

from openhound_azure_devops.graph import ADONode, ADONodeProperties
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOResourceProperties(ADONodeProperties):
    """Properties for an Azure DevOps environment resource node.

    Attributes:
        name: The resource name.
        resource_type: The resource type (e.g., virtual machine, kubernetes).
    """
    name: str
    resource_type: str | None = None


@app.asset(
    node=NodeDef(
        kind=nk.ADO_RESOURCE,
        description="Azure DevOps environment resource (VM/K8s)",
        icon="cpu",
        properties=ADOResourceProperties,
    ),
)
class ADOResource(BaseAsset):
    id: str
    name: str
    resource_type: str | None = None
    org_id: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOResourceProperties(
            node_id=self.id,
            name=self.name,
            resource_type=self.resource_type,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_RESOURCE])
