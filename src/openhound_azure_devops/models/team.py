from openhound.core.asset import BaseAsset, NodeDef

from openhound_azure_devops.graph import ADONode, ADONodeProperties
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


class ADOTeamProperties(ADONodeProperties):
    """Properties for an Azure DevOps team node.

    Attributes:
        name: The team name.
        description: The team description.
    """
    name: str
    description: str | None = None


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
    description: str | None = None
    org_id: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOTeamProperties(
            node_id=self.id,
            name=self.name,
            description=self.description,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_TEAM])
