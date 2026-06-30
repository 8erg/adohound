from openhound.core.asset import BaseAsset, NodeDef

from dataclasses import dataclass

from openhound_azure_devops.graph import ADONode, ADONodeProperties
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOExtensionProperties(ADONodeProperties):
    """Properties for an Azure DevOps extension node.

    Attributes:
        name: The extension name.
        publisher: The extension publisher.
        version: The extension version.
    """
    name: str
    publisher: str | None = None
    version: str | None = None


@app.asset(
    node=NodeDef(
        kind=nk.ADO_EXTENSION,
        description="Azure DevOps extension",
        icon="puzzle",
        properties=ADOExtensionProperties,
    ),
)
class ADOExtension(BaseAsset):
    id: str
    name: str
    publisher: str | None = None
    version: str | None = None
    org_id: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOExtensionProperties(
            node_id=self.id,
            name=self.name,
            publisher=self.publisher,
            version=self.version,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_EXTENSION])
