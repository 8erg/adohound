from openhound.core.asset import BaseAsset, NodeDef

from dataclasses import dataclass

from openhound_azure_devops.graph import ADONode, ADONodeProperties
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOTeamProperties(ADONodeProperties):
    """Properties for an Azure DevOps team node.

    Attributes:
        name: The team name.
        description: The team description.
    """
    name: str
    description: str 


@app.asset(
    node=NodeDef(
        kind=nk.ADO_TEAM,
        description="Azure DevOps team",
        icon="users",
        properties=ADOTeamProperties,
    ),
)
class ADOTeam(BaseAsset):
    id: str
    name: str
    description: str 
    org_id: str
    org_name: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOTeamProperties(
            node_id=self.id,
            org_id=self.org_id,
            org_name=self.org_name,
            name=self.name,
            description=self.description,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_TEAM])
