from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOOrgProperties(ADONodeProperties):
    """Properties for an Azure DevOps organization node.

    Attributes:
        name: The organization name.
        description: The organization description.
    """
    account_id: str

@app.asset(
    node=NodeDef(
        kind=nk.ADO_ORG,
        description="Azure DevOps organization",
        icon="building",
        properties=ADOOrgProperties,
    ),
    edges=[],
)
class ADOOrg(BaseAsset):
    id: str
    name: str
    account_id: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOOrgProperties(
            node_id=self.id,
            name=self.name,
            account_id=self.account_id,
            displayname=self.name,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_ORG])

    @property
    def edges(self):
        yield from ()
