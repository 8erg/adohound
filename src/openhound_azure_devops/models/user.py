from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from openhound_azure_devops.graph import ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


class ADOUserProperties(ADONodeProperties):
    """Properties for an Azure DevOps user node.

    Attributes:
        display_name: The display name of the user.
        mail: The email address of the user.
        principal_name: The user principal name.
    """
    display_name: str
    mail: str | None = None
    principal_name: str | None = None


@app.asset(
    node=NodeDef(
        kind=nk.ADO_USER,
        description="Azure DevOps user",
        icon="user",
        properties=ADOUserProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.MEMBER_OF, description="User is member of group"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.CAN_MANAGE_GROUP, description="User can manage group"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.CAN_ASSIGN_TO, description="User can assign to group at project scope"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_USER, kind=ek.CAN_MANAGE_USER, description="User can manage another user"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_USER, kind=ek.CAN_ASSIGN_TO, description="User can assign to user at project scope"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_ACCESS, description="User can access project"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_TEAM, kind=ek.CAN_ASSIGN_TO, description="User can assign to team at user/project scope"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PIPELINE, kind=ek.HAS_PERMISSION, description="User has permission on pipeline"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_VARIABLEGROUP, kind=ek.CAN_ACCESS, description="User can access variable group"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_EXTERNALIDENTITY, kind=ek.LINKED_TO, description="User linked to external identity"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_AGENTPOOL, kind=ek.HAS_PERMISSION, description="User has permission on agent pool"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_ENV, kind=ek.HAS_PERMISSION, description="User has permission on environment"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_ARTIFACT, kind=ek.HAS_PERMISSION, description="User has permission on artifact"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_EXTENSION, kind=ek.CAN_MANAGE, description="User can manage extension"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_TEAM, kind=ek.CAN_MANAGE, description="User can manage team"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_SERVICECONNECTION, kind=ek.HAS_PERMISSION, description="User has permission on service connection"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_REPO, kind=ek.HAS_PERMISSION, description="User has permission on repo"),
    ],
)
class ADOUser(BaseAsset):
    id: str
    display_name: str
    mail: str | None = None
    principal_name: str | None = None
    org_id: str
    pat_ids: list[str] = []
    member_of_group_ids: list[str] = []
    managed_group_ids: list[str] = []
    assign_group_project_ids: list[dict[str, str]] = []
    managed_user_ids: list[str] = []
    assign_user_project_ids: list[dict[str, str]] = []
    accessible_project_ids: list[str] = []
    assign_team_ids: list[dict[str, str]] = []
    permission_pipeline_ids: list[str] = []
    accessible_variable_group_ids: list[str] = []
    linked_external_identity_ids: list[str] = []
    permission_agent_pool_ids: list[str] = []
    permission_env_ids: list[str] = []
    permission_artifact_ids: list[str] = []
    managed_extension_ids: list[str] = []
    managed_team_ids: list[str] = []
    permission_service_connection_ids: list[str] = []
    permission_repo_ids: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOUserProperties(
            node_id=self.id,
            name=self.display_name,
            displayname=self.display_name,
            #mail=self.mail,
            #principal_name=self.principal_name,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_USER])

    @property
    def edges(self):
        for pat_id in self.pat_ids:
            yield Edge(
                kind=ek.CAN_ACCESS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_PAT,
                    property_matchers=[PropertyMatch(key="node_id", value=pat_id)],
                ),
            )
        for gid in self.member_of_group_ids:
            yield Edge(
                kind=ek.MEMBER_OF,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_GROUP,
                    property_matchers=[PropertyMatch(key="node_id", value=gid)],
                ),
            )
        for gid in self.managed_group_ids:
            yield Edge(
                kind=ek.CAN_MANAGE_GROUP,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=gid, match_by="id"),
            )
        for item in self.assign_group_project_ids:
            yield Edge(
                kind=ek.CAN_ASSIGN_TO,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=item["group_id"], match_by="id"),
                description=f"Scope: project {item.get('project_id', 'unknown')}",
            )
        for uid in self.managed_user_ids:
            yield Edge(
                kind=ek.CAN_MANAGE_USER,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=uid, match_by="id"),
            )
        for item in self.assign_user_project_ids:
            yield Edge(
                kind=ek.CAN_ASSIGN_TO,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=item["user_id"], match_by="id"),
                description=f"Scope: project {item.get('project_id', 'unknown')}",
            )
        for pid in self.accessible_project_ids:
            yield Edge(
                kind=ek.CAN_ACCESS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=pid, match_by="id"),
            )
        for item in self.assign_team_ids:
            yield Edge(
                kind=ek.CAN_ASSIGN_TO,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=item.get("user_id", item.get("team_id")), match_by="id"),
                description=f"Scope: project {item.get('project_id', 'unknown')} team {item.get('team_id', 'unknown')}",
            )
        for pid in self.permission_pipeline_ids:
            yield Edge(
                kind=ek.HAS_PERMISSION,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=pid, match_by="id"),
            )
        for vgid in self.accessible_variable_group_ids:
            yield Edge(
                kind=ek.CAN_ACCESS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_VARIABLEGROUP,
                    property_matchers=[PropertyMatch(key="node_id", value=vgid)],
                ),
            )
        for eid in self.linked_external_identity_ids:
            yield Edge(
                kind=ek.LINKED_TO,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_EXTERNALIDENTITY,
                    property_matchers=[PropertyMatch(key="node_id", value=eid)],
                ),
            )
        for pid in self.permission_agent_pool_ids:
            yield Edge(
                kind=ek.HAS_PERMISSION,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=pid, match_by="id"),
            )
        for eid in self.permission_env_ids:
            yield Edge(
                kind=ek.HAS_PERMISSION,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_ENV,
                    property_matchers=[PropertyMatch(key="node_id", value=eid)],
                ),
            )
        for aid in self.permission_artifact_ids:
            yield Edge(
                kind=ek.HAS_PERMISSION,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_ARTIFACT,
                    property_matchers=[PropertyMatch(key="node_id", value=aid)],
                ),
            )
        for eid in self.managed_extension_ids:
            yield Edge(
                kind=ek.CAN_MANAGE,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=eid, match_by="id"),
            )
        for tid in self.managed_team_ids:
            yield Edge(
                kind=ek.CAN_MANAGE,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=tid, match_by="id"),
            )
        for scid in self.permission_service_connection_ids:
            yield Edge(
                kind=ek.HAS_PERMISSION,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_SERVICECONNECTION,
                    property_matchers=[PropertyMatch(key="node_id", value=scid)],
                ),
            )
        for rid in self.permission_repo_ids:
            yield Edge(
                kind=ek.HAS_PERMISSION,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=rid, match_by="id"),
            )
