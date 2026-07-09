from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app

@dataclass(kw_only=True)
class ADOUserProperties(ADONodeProperties):
    """Properties for an Azure DevOps user node.

    Attributes:
        display_name: The display name of the user.
        mail: The email address of the user.
        principal_name: The user principal name.
    """
    org_name: str

@app.asset(
    node=NodeDef(
        kind=nk.ADO_USER,
        description="Azure DevOps user",
        icon="user",
        properties=ADOUserProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.MEMBER_OF, description="User is member of group"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_ACCESS, description="User can access project"),
    ],
)
class ADOUser(BaseAsset):
    id: str
    org_name: str
    display_name: str
    member_of_group_ids: list[str] = []
    project_ids: list[str] = []
    #project_permissions: {} = {}

    @property
    def as_node(self) -> ADONode:
        properties = ADOUserProperties(
            node_id=self.id,
            name=self.display_name,
            org_name=self.org_name,
            displayname=self.display_name,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_USER])

    @property
    def edges(self):
        for gid in self.member_of_group_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.MEMBER_OF,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=gid, match_by="id"),
            )
        for pid in self.project_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.CAN_ACCESS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=pid, match_by="id"),
            )
