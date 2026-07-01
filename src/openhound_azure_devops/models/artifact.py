from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOArtifactProperties(ADONodeProperties):
    """Properties for an Azure DevOps artifact/package node.

    Attributes:
        name: The artifact name.
        description: The artifact description.
    """
    name: str
    description: str 


@app.asset(
    node=NodeDef(
        kind=nk.ADO_ARTIFACT,
        description="Azure DevOps artifact or package",
        icon="package",
        properties=ADOArtifactProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_ARTIFACT, end=nk.ADO_FEED, kind=ek.HAS, description="Artifact has feed"),
    ],
)
class ADOArtifact(BaseAsset):
    id: str
    name: str
    description: str
    org_id: str
    feed_ids: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOArtifactProperties(
            node_id=self.id,
            name=self.name,
            description=self.description,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_ARTIFACT])

    @property
    def edges(self):
        for fid in self.feed_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_FEED,
                    property_matchers=[PropertyMatch(key="node_id", value=fid)],
                ),
            )
