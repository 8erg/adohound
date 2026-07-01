from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOProjectProperties(ADONodeProperties):
    """Properties for an Azure DevOps project node.

    Attributes:
        name: The project name.
        description: The project description.
        visibility: The project visibility (public or private).
    """
    name: str
    description: str | None = None
    visibility: str | None = None


@app.asset(
    node=NodeDef(
        kind=nk.ADO_PROJECT,
        description="Azure DevOps project",
        icon="folder",
        properties=ADOProjectProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_PIPELINE, kind=ek.HAS, description="Project has pipeline"),
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_TEAM, kind=ek.HAS, description="Project has team"),
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_ARTIFACT, kind=ek.HAS, description="Project has artifact"),
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_REPO, kind=ek.HAS, description="Project has repo"),
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_ENV, kind=ek.HAS, description="Project has environment"),
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_USER, kind=ek.HAS, description="Project has user"),
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_GROUP, kind=ek.HAS, description="Project has group"),
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_VARIABLEGROUP, kind=ek.HAS, description="Project has variable group"),
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_SERVICECONNECTION, kind=ek.HAS, description="Project has service connection"),
        EdgeDef(start=nk.ADO_PROJECT, end=nk.XAML_BUILD_SERVICES, kind=ek.HAS, description="Project has XAML build services"),
        EdgeDef(start=nk.ADO_PROJECT, end=nk.SERVICE_HOOKS, kind=ek.HAS, description="Project has service hooks"),
    ],
)
class ADOProject(BaseAsset):
    id: str
    name: str
    description: str 
    visibility: str
    org_id: str
    pipeline_ids: list[str] = []
    team_ids: list[str] = []
    artifact_ids: list[str] = []
    repo_ids: list[str] = []
    env_ids: list[str] = []
    user_ids: list[str] = []
    group_ids: list[str] = []
    variable_group_ids: list[str] = []
    service_connection_ids: list[str] = []
    xaml_build_service_ids: list[str] = []
    service_hook_ids: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOProjectProperties(
            node_id=self.id,
            displayname=self.name,
            name=self.name,
            description=self.description,
            visibility=self.visibility,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_PROJECT])

    @property
    def edges(self):
        for pid in self.pipeline_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=pid, match_by="id"),
            )
        for tid in self.team_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=tid, match_by="id"),
            )
        for aid in self.artifact_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_ARTIFACT,
                    property_matchers=[PropertyMatch(key="node_id", value=aid)],
                ),
            )
        for rid in self.repo_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_REPO,
                    property_matchers=[PropertyMatch(key="node_id", value=rid)],
                ),
            )
        for eid in self.env_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_ENV,
                    property_matchers=[PropertyMatch(key="node_id", value=eid)],
                ),
            )
        for uid in self.user_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=uid, match_by="id"),
            )
        for gid in self.group_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=gid, match_by="id"),
            )
        for vgid in self.variable_group_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_VARIABLEGROUP,
                    property_matchers=[PropertyMatch(key="node_id", value=vgid)],
                ),
            )
        for scid in self.service_connection_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_SERVICECONNECTION,
                    property_matchers=[PropertyMatch(key="node_id", value=scid)],
                ),
            )
        for xid in self.xaml_build_service_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=xid, match_by="id"),
            )
        for shid in self.service_hook_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=shid, match_by="id"),
            )
