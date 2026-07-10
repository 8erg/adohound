from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app
from openhound_azure_devops.utils.util import map_permissions_to_edges

@dataclass(kw_only=True)
class ADOUserProperties(ADONodeProperties):
    """Properties for an Azure DevOps user node.

    Attributes:
        display_name: The display name of the user.
        mail: The email address of the user.
        principal_name: The user principal name.
    """

@app.asset(
    node=NodeDef(
        kind=nk.ADO_USER,
        description="Azure DevOps user",
        icon="user",
        properties=ADOUserProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.MEMBER_OF, description="User is member of group"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_UPDATE_VISIBILITY, description="User can update visibility of the project"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_MANAGE_PROP, description="User can manage properties of the project"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_EDIT_INFO, description="User can edit project information"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_ADMINISTER_BUILD, description="User can administer a build in the project"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_START_BUILD, description="User can start a build in the project"),
    ],  
)
class ADOUser(BaseAsset):
    id: str
    org_id: str
    org_name: str
    display_name: str
    member_of_group_ids: list[str] = []
    project_ids: list[str] = []
    project_permissions: dict = {}

    @property
    def as_node(self) -> ADONode:
        properties = ADOUserProperties(
            node_id=self.id,
            org_id=self.org_id,
            org_name=self.org_name,
            name=self.display_name,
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
        for pid,perms in self.project_permissions.items():
            for perm_name in perms.get("effective_allows",[]):
                edge = map_permissions_to_edges(perm_name)
                if edge:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=map_permissions_to_edges(perm_name),
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=pid,match_by="id")
                    )
