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
    is_hosted: str
    is_legacy: str
    size: str

@app.asset(
    node=NodeDef(
        kind=nk.ADO_AGENTPOOL,
        description="Azure DevOps agent pool",
        icon="hard-drive",
        properties=ADOAgentPoolProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_ORG, end=nk.ADO_AGENTPOOL, kind=ek.CONTAINS, description="ORG contains agent pool"),
    ],
)
class ADOAgentPool(BaseAsset):
    id: str
    name: str
    org_name: str
    pool_type: str 
    is_hosted: str
    is_legacy: str
    size: str
    #agent_ids: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOAgentPoolProperties(
            node_id=self.id,
            name=self.name,
            displayname=self.name,
            pool_type=self.pool_type,
            is_hosted=self.is_hosted,
            is_legacy=self.is_legacy,
            size=self.size,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_AGENTPOOL])

    @property
    def edges(self):
        yield Edge(
            properties=ADOEdgeProperties(),
            kind=ek.CONTAINS,
            start=ConditionalEdgePath(
                kind=nk.ADO_ORG,
                property_matchers=[PropertyMatch(key="displayname", value=self.org_name)]
            ),
            end=EdgePath(value=self.as_node.id,match_by="id")
        )
