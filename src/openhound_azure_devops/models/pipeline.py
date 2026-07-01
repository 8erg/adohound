from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOPipelineProperties(ADONodeProperties):
    """Properties for an Azure DevOps pipeline node.

    Attributes:
        name: The pipeline name.
        folder: The pipeline folder path.
        project_id: The project this pipeline belongs to.
    """
    name: str
    folder: str | None = None
    project_id: str


@app.asset(
    node=NodeDef(
        kind=nk.ADO_PIPELINE,
        description="Azure DevOps pipeline",
        icon="zap",
        properties=ADOPipelineProperties,
    ),
    edges=[
   #     EdgeDef(start=nk.ADO_PIPELINE, end=nk.ADO_VARIABLEGROUP, kind=ek.HAS_PERMISSION, description="Pipeline has permission to variable group"),
    #    EdgeDef(start=nk.ADO_PIPELINE, end=nk.ADO_REPO, kind=ek.CAN_RUN_ON, description="Pipeline can run on repo"),
 #       EdgeDef(start=nk.ADO_PIPELINE, end=nk.ADO_AGENTPOOL, kind=ek.HAS_PERMISSION, description="Pipeline has permission on agent pool"),
     #   EdgeDef(start=nk.ADO_PIPELINE, end=nk.ADO_SERVICECONNECTION, kind=ek.HAS_PERMISSION, description="Pipeline has permission on service connection"),
      #  EdgeDef(start=nk.ADO_PIPELINE, end=nk.ADO_ENV, kind=ek.HAS_PERMISSION, description="Pipeline has permission on environment"),
    ],
)
class ADOPipeline(BaseAsset):
    id: str
    name: str
    folder: str | None = None
    project_id: str
    org_id: str
    variable_group_ids: list[str] = []
    repo_ids: list[str] = []
    agent_pool_ids: list[str] = []
    service_connection_ids: list[str] = []
    env_ids: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOPipelineProperties(
            node_id=self.id,
            name=self.name,
            folder=self.folder,
            project_id=self.project_id,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_PIPELINE])

    @property
    def edges(self):
        for vgid in self.variable_group_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS_PERMISSION,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_VARIABLEGROUP,
                    property_matchers=[PropertyMatch(key="node_id", value=vgid)],
                ),
            )
        for rid in self.repo_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.CAN_RUN_ON,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=rid, match_by="id"),
            )
        for pid in self.agent_pool_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS_PERMISSION,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=pid, match_by="id"),
            )
        for scid in self.service_connection_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS_PERMISSION,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_SERVICECONNECTION,
                    property_matchers=[PropertyMatch(key="node_id", value=scid)],
                ),
            )
        for eid in self.env_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS_PERMISSION,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_ENV,
                    property_matchers=[PropertyMatch(key="node_id", value=eid)],
                ),
            )
