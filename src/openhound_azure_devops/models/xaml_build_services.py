from openhound.core.asset import BaseAsset, NodeDef

from dataclasses import dataclass

from openhound_azure_devops.graph import ADONode, ADONodeProperties
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class XamlBuildServicesProperties(ADONodeProperties):
    """Properties for a XAML build services node.

    Attributes:
        name: The service name.
    """
    name: str


@app.asset(
    node=NodeDef(
        kind=nk.XAML_BUILD_SERVICES,
        description="Azure DevOps XAML build services",
        icon="wrench",
        properties=XamlBuildServicesProperties,
    ),
)
class ADOXamlBuildServices(BaseAsset):
    id: str
    name: str
    org_id: str

    @property
    def as_node(self) -> ADONode:
        properties = XamlBuildServicesProperties(
            node_id=self.id,
            name=self.name,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.XAML_BUILD_SERVICES])
