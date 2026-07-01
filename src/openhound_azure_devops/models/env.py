from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOEnvProperties(ADONodeProperties):
    """Properties for an Azure DevOps environment node.

    Attributes:
        name: The environment name.
        description: The environment description.
    """
    name: str
    description: str | None = None


@app.asset(
    node=NodeDef(
        kind=nk.ADO_ENV,
        description="Azure DevOps environment",
        icon="server",
        properties=ADOEnvProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_ENV, end=nk.ADO_RESOURCE, kind=ek.HAS, description="Environment has resource"),
    ],
)
class ADOEnv(BaseAsset):
    id: str
    name: str
    description: str
    org_id: str
    resource_ids: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOEnvProperties(
            node_id=self.id,
            name=self.name,
            description=self.description,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_ENV])

    @property
    def edges(self):
        for rid in self.resource_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_RESOURCE,
                    property_matchers=[PropertyMatch(key="node_id", value=rid)],
                ),
            )
