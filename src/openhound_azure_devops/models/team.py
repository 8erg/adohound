from openhound.core.asset import BaseAsset, NodeDef,EdgeDef 
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOTeamProperties(ADONodeProperties):
    """Properties for an Azure DevOps team node.

    Attributes:
        name: The team name.
        description: The team description.
    """
    url: str 
    name: str


@app.asset(
    node=NodeDef(
        kind=nk.ADO_TEAM,
        description="Azure DevOps team",
        icon="users",
        properties=ADOTeamProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_TEAM, kind=ek.MEMBER_OF, description="User is member of this team"),
    ]
)
class ADOTeam(BaseAsset):
    id: str
    name: str
    url: str
    #domain: str
    project_id: str
    org_id: str
    org_name: str
    members: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOTeamProperties(
            node_id=self.id,
            org_id=self.org_id,
            url=self.url,
            org_name=self.org_name,
            displayname=self.name,
            name=self.name,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_TEAM])

    @property
    def edges(self):
        for mid in self.members:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.MEMBER_OF,
                start=EdgePath(value=mid, match_by="id"),
                end=EdgePath(value=self.as_node.id, match_by="id"),
            )
