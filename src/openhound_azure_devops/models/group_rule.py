from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app
from openhound_azure_devops.utils.util import map_permissions_to_edges


@dataclass(kw_only=True)
class ADOGroupRuleProperties(ADONodeProperties):
    license: str
    description: str | None = None
    security_descriptor: str


@app.asset(
    node=NodeDef(
        kind=nk.ADO_GROUP_RULE,
        description="Azure DevOps group rule",
        icon="users",
        properties=ADOGroupRuleProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_GROUP_RULE, end=nk.ADO_PROJECT, kind=ek.CAN_MANAGE_PROP, description="Group can manage properties of the project"),
        EdgeDef(start=nk.ADO_GROUP_RULE, end=nk.ADO_PROJECT, kind=ek.CAN_EDIT_INFO, description="Group can edit project information"),
        EdgeDef(start=nk.ADO_GROUP_RULE, end=nk.ADO_PROJECT, kind=ek.CAN_ADMINISTER_BUILD, description="Group can administer a build in the project"),
        EdgeDef(start=nk.ADO_GROUP_RULE, end=nk.ADO_PROJECT, kind=ek.CAN_START_BUILD, description="Group can start a build in the project"),
    ],
)
class ADOGroupRule(BaseAsset):
    id: str
    org_id: str
    license: str
    org_name: str
    description: str 
    display_name: str
    security_descriptor: str
    project_permissions: dict = {}
    member_of_group_ids: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOGroupRuleProperties(
            node_id=self.id,
            name=self.display_name,
            displayname=self.display_name,
            description=self.description,
            security_descriptor=self.security_descriptor,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_GROUP_RULE])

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
        for ap_id,perms in self.ap_permissions.items():
            for perm_name in perms.get("effective_allows",[]):
                edge = map_permissions_to_edges(perm_name)
                if edge:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=map_permissions_to_edges(perm_name),
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=ap_id,match_by="id")
                    )
