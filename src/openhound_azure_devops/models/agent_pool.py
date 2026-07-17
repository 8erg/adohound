from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOAgentPoolProperties(ADONodeProperties):
    """Properties for an Azure DevOps agent pool node.

    Attributes:
        name: The agent pool name.
        pool_type: The type of agent pool (e.g., hosted, private).
    """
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
        EdgeDef(start=nk.ADO_AGENTPOOL, end=nk.ADO_AGENT, kind=ek.HAS, description="Agent pool has agent"),
    ],
)
class ADOAgentPool(BaseAsset):
    id: str
    name: str
    pool_type: str | None = None
    isHosted: str
    isLegacy: str
    size: str
    org_id: str
    org_name: str
    agent_ids: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOAgentPoolProperties(
            node_id=self.id,
            org_id=self.org_id,
            org_name=self.org_name,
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
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_AGENT,
                    property_matchers=[PropertyMatch(key="node_id", value=aid)],
                ),
            )
