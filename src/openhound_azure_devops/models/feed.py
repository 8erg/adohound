from openhound.core.asset import BaseAsset, NodeDef

from dataclasses import dataclass

from openhound_azure_devops.graph import ADONode, ADONodeProperties
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOFeedProperties(ADONodeProperties):
    """Properties for an Azure DevOps feed node.

    Attributes:
        name: The feed name.
        visibility: The feed visibility (e.g., organization, private).
    """
    name: str
    visibility: str | None = None


@app.asset(
    node=NodeDef(
        kind=nk.ADO_FEED,
        description="Azure DevOps artifact feed",
        icon="database",
        properties=ADOFeedProperties,
    ),
)
class ADOFeed(BaseAsset):
    id: str
    name: str
    visibility: str | None = None
    org_id: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOFeedProperties(
            node_id=self.id,
            name=self.name,
            visibility=self.visibility,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_FEED])
