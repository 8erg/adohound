from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOAgentPoolProperties(ADONodeProperties):
    pool_type: str | None = None
    isHosted: str
    isLegacy: str
    size: str

@app.asset(
    node=NodeDef(
        kind=nk.ADO_AGENTPOOL,
        description="Azure DevOps agent pool",
        icon="hard-drive",
        properties=ADOAgentPoolProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_AGENTPOOL, end=nk.ADO_AGENT, kind=ek.CONTAINS, description="Agent pool has agent"),
    ],
)
class ADOAgentPool(BaseAsset):
    id: str
    name: str
    pool_type: str | None = None
    isHosted: str
    isLegacy: str
    size: str
    #agent_ids: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOAgentPoolProperties(
            node_id=self.id,
            name=self.name,
            displayname=self.name,
            pool_type=self.pool_type,
            isHosted=self.isHosted,
            isLegacy=self.isLegacy,
            size=self.size,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_AGENTPOOL])

    @property
    def edges(self):
        for aid in self.agent_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.CONTAINS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=aid, match_by="id")
            )
