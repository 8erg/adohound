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
    folder: str = ""
    pipeline_type: str
    queueStatus: str = ""
    created_date: str


@app.asset(
    node=NodeDef(
        kind=nk.ADO_PIPELINE,
        description="Azure DevOps pipeline",
        icon="bolt",
        properties=ADOPipelineProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_PIPELINE, end=nk.ADO_AGENTPOOL, kind=ek.RUN_WITH, description="Pipeline has permission on agent pool"),
    ],
)
class ADOPipeline(BaseAsset):
    id: str
    name: str
    folder: str = ""
    pipeline_type: str
    queueStatus: str = ""
    created_date: str
    org_id: str
    org_name: str
    agent_pool_names: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOPipelineProperties(
            node_id=self.id,
            org_id=self.org_id,
            org_name=self.org_name,
            displayname=self.name,
            name=self.name,
            folder=self.folder,
            pipeline_type=self.pipeline_type,
            queueStatus=self.queueStatus,
            created_date=self.created_date,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_PIPELINE])

    @property
    def edges(self):
        for pname in self.agent_pool_names:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.RUN_WITH,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=pname, match_by="id"),
            )
