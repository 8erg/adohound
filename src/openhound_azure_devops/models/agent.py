from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import  Edge, EdgePath
from dataclasses import dataclass
from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOAgentProperties(ADONodeProperties):
    os: str
    enabled: str
    status: str
    version: str
    status: str 

@app.asset(
    node=NodeDef(
        kind=nk.ADO_AGENT,
        description="Azure DevOps pipeline agent",
        icon="terminal",
        properties=ADOAgentProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_AGENTPOOL, end=nk.ADO_AGENT, kind=ek.CONTAINS, description="Agent Pool contains agent")
    ]
)
class ADOAgent(BaseAsset):
    id: str
    name: str
    os: str
    enabled: str
    status: str
    version: str
    ap_id:str

    @property
    def as_node(self) -> ADONode:
        properties = ADOAgentProperties(
            node_id=self.id,
            name=self.name,
            displayname=self.name,
            os=self.os,
            enabled=self.enabled,
            status=self.status,
            version=self.version,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_AGENT])

    @property
    def edges(self):
        if self.ap_id:
            yield Edge(
                properties=ADOEdgeProperties(), 
                kind=ek.CONTAINS,
                start=EdgePath(value=self._lookup.find_ap_by_ap_id(self.ap_id), match_by="id"),
                end=EdgePath(value=self.as_node.id, match_by="id"),
            )
