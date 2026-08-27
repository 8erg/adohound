from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOArtifactProperties(ADONodeProperties):
    protocol_type: str
    latest_version: str

@app.asset(
    node=NodeDef(
        kind=nk.ADO_ARTIFACT,
        description="Azure DevOps artifact",
        icon="",
        properties=ADOArtifactProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_FEED, end=nk.ADO_ARTIFACT, kind=ek.CONTAINS, description="Feed contains Artifact"),
    ],
)
class ADOArtifact(BaseAsset):
    id: str
    name: str
    org_name: str
    protocol_type: str 
    latest_version: str
    feed_id: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOArtifactProperties(
            node_id=self.id,
            name=self.name,
            displayname=self.name,
            protocol_type=self.protocol_type,
            latest_version=self.latest_version,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_ARTIFACT])

    @property
    def edges(self):
        yield Edge(properties=ADOEdgeProperties(), 
            kind=ek.CONTAINS,
            start=EdgePath(value=self.feed_id, match_by="id"),
            end=EdgePath(value=self.as_node.id, match_by="id"),
        )
