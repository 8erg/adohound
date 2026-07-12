from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app
from openhound_azure_devops.utils.util import map_permissions_to_edges


@dataclass(kw_only=True)
class ADOGroupProperties(ADONodeProperties):
    """Properties for an Azure DevOps group node.

    Attributes:
        display_name: The display name of the group.
        description: The group description.
        is_aad: Whether the group is backed by Entra ID (Azure AD).
    """
    org_name: str
    domain: str
    group_type: str
    description: str | None = None
    security_descriptor: str
    identity_descriptor: str
    special_type: str


@app.asset(
    node=NodeDef(
        kind=nk.ADO_GROUP,
        description="Azure DevOps group",
        icon="users",
        properties=ADOGroupProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_GROUP, kind=ek.MEMBER_OF, description="Group is member of group"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.MEMBER_OF, description="User is member of group"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PROJECT, kind=ek.CAN_MANAGE_PROP, description="Group can manage properties of the project"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PROJECT, kind=ek.CAN_EDIT_INFO, description="Group can edit project information"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PROJECT, kind=ek.CAN_ADMINISTER_BUILD, description="Group can administer a build in the project"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PROJECT, kind=ek.CAN_START_BUILD, description="Group can start a build in the project"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.CAN_VIEW_IDENTITY_INFO, description="User can view group identity info"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.CAN_EDIT_IDENTITY_INFO, description="User can edit group identity"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.CAN_MANAGE_GROUP_MEMBERSHIP, description="User can manage group membership"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.CAN_CREATE_IDENTITY_SCOPES, description="User can create identity scope"),
    ],
)
class ADOGroup(BaseAsset):
    id: str
    display_name: str
    description: str | None = None
    org_id: str
    domain: str
    org_name: str
    group_type: str
    special_type: str
    identity_descriptor: str
    group_members_ids: list[str] = []
    user_members_ids: list[str] = []
    security_descriptor: str
    project_permissions: dict = {}
    group_permissions: dict = {}

    @property
    def as_node(self) -> ADONode:
        properties = ADOGroupProperties(
            node_id=self.id,
            org_id=self.org_id,
            org_name=self.org_name,
            domain=self.domain,
            name=self.display_name,
            group_type=self.group_type,
            displayname=self.display_name,
            description=self.description,
            special_type=self.special_type,
            identity_descriptor=self.identity_descriptor,
            security_descriptor=self.security_descriptor,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_GROUP])

    @property
    def edges(self):
        for gid in self.group_members_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.MEMBER_OF,
                start=EdgePath(value=gid, match_by="id"),
                end=EdgePath(value=self.as_node.id, match_by="id"),
            )
        for uid in self.user_members_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.MEMBER_OF,
                start=EdgePath(value=uid, match_by="id"),
                end=EdgePath(value=self.as_node.id, match_by="id"),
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
        for pid,perms in self.group_permissions.items():
            for perm_name in perms.get("effective_allows",[]):
                edge = map_permissions_to_edges(perm_name)
                if edge:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=map_permissions_to_edges(perm_name),
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=pid,match_by="id")
                    )