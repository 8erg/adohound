from openhound.core.asset import BaseAsset, NodeDef

from dataclasses import dataclass

from openhound_azure_devops.graph import ADONode, ADONodeProperties
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOServiceConnectionProperties(ADONodeProperties):
    """Properties for an Azure DevOps service connection node.

    Attributes:
        name: The service connection name.
        connection_type: The type of service connection (e.g., GitHub, AzureRM).
    """
    name: str
    connection_type: str | None = None


@app.asset(
    node=NodeDef(
        kind=nk.ADO_SERVICECONNECTION,
        description="Azure DevOps service connection",
        icon="link",
        properties=ADOServiceConnectionProperties,
    ),
)
class ADOServiceConnection(BaseAsset):
    id: str
    name: str
    connection_type: str | None = None
    org_id: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOServiceConnectionProperties(
            node_id=self.id,
            name=self.name,
            connection_type=self.connection_type,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_SERVICECONNECTION])
