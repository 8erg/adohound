from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOGroupProperties(ADONodeProperties):
    """Properties for an Azure DevOps group node.

    Attributes:
        display_name: The display name of the group.
        description: The group description.
    """
    description: str | None = None


@app.asset(
    node=NodeDef(
        kind=nk.ADO_GROUP,
        description="Azure DevOps group",
        icon="users",
        properties=ADOGroupProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_GROUP, kind=ek.MEMBER_OF, description="Group is member of group"),
    ],
)
class ADOGroup(BaseAsset):
    id: str
    display_name: str
    description: str | None = None
    org_id: str
    member_of_group_ids: list[str] = []
    managed_group_ids: list[str] = []
    assign_group_project_ids: list[dict[str, str]] = []
    managed_user_ids: list[str] = []
    assign_user_project_ids: list[dict[str, str]] = []
    accessible_project_ids: list[str] = []
    assign_team_ids: list[dict[str, str]] = []
    permission_pipeline_ids: list[str] = []
    accessible_variable_group_ids: list[str] = []
    permission_agent_pool_ids: list[str] = []
    permission_env_ids: list[str] = []
    permission_artifact_ids: list[str] = []
    managed_extension_ids: list[str] = []
    managed_team_ids: list[str] = []
    permission_service_connection_ids: list[str] = []
    permission_repo_ids: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOGroupProperties(
            node_id=self.id,
            name=self.display_name,
            displayname=self.display_name,
            description=self.description,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_GROUP])

    @property
    def edges(self):
        for gid in self.member_of_group_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.MEMBER_OF,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=gid, match_by="id"),
            )
