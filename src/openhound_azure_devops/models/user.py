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

@app.asset(
    node=NodeDef(
        kind=nk.ADO_USER,
        description="Azure DevOps user",
        icon="user",
        properties=ADOUserProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.MEMBER_OF, description="User is member of group"),
    ],
)
class ADOUser(BaseAsset):
    id: str
    display_name: str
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
