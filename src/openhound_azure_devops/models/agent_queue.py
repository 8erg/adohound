from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOAgentQueueProperties(ADONodeProperties):
    name: str
    
@app.asset(
    node=NodeDef(
        kind=nk.ADO_AGENT_QUEUE,
        description="Azure DevOps Agent Queue",
        icon="",
        properties=ADOAgentQueueProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_AGENT_QUEUE, kind=ek.CAN_USE, description="Project can use agent queue"),
        EdgeDef(start=nk.ADO_PIPELINE, end=nk.ADO_AGENT_QUEUE, kind=ek.CAN_USE, description="Pipeline can use agent queue"),
        EdgeDef(start=nk.ADO_AGENT_QUEUE, end=nk.ADO_AGENTPOOL, kind=ek.REPRESENTS_AT_PROJECT_LEVEL, description="Agent Queue represents Agent Pool"),
    ],
)
class ADOAgentQueue(BaseAsset):
    id: str
    name: str
    org_name: str
    queue_id: str
    pool_id: str 
    project_id: str
    authorized_pipelines: list

    @property
    def as_node(self) -> ADONode:
        properties = ADOAgentQueueProperties(
            node_id=self.id,
            name=self.name,
            displayname=self.name,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_AGENT_QUEUE])

    @property
    def edges(self):
        yield Edge(properties=ADOEdgeProperties(), 
            kind=ek.CAN_USE,
            start=EdgePath(value=self._lookup.find_project_by_project_id(self.project_id), match_by="id"),
            end=EdgePath(value=self.as_node.id, match_by="id"),
        )
        yield Edge(properties=ADOEdgeProperties(), 
            kind=ek.REPRESENTS_AT_PROJECT_LEVEL,
            start=EdgePath(value=self.as_node.id, match_by="id"),
            end=EdgePath(value=self._lookup.find_ap_by_ap_id(self.pool_id), match_by="id")
        )
        for pid in self.authorized_pipelines:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.CAN_USE,
                start=EdgePath(value=self._lookup.find_pipeline_by_pipeline_id(pid), match_by="id"),
                end=EdgePath(value=self.as_node.id, match_by="id"),
            )
