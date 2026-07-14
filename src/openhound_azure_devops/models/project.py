from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOProjectProperties(ADONodeProperties):
    """Properties for an Azure DevOps project node.

    Attributes:
        name: The project name.
        description: The project description.
        visibility: The project visibility (public or private).
    """
    name: str
    description: str | None = None
    visibility: str | None = None


@app.asset(
    node=NodeDef(
        kind=nk.ADO_PROJECT,
        description="Azure DevOps project",
        icon="folder",
        properties=ADOProjectProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_ORG, end=nk.ADO_PROJECT, kind=ek.CONTAINS, description="ORG contains project"),
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_PIPELINE, kind=ek.CONTAINS, description="Project contains pipeline"),
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_VARIABLEGROUP, kind=ek.CONTAINS, description="Project contains variable group"),
    ],
)
class ADOProject(BaseAsset):
    id: str
    name: str
    description: str 
    visibility: str
    org_id: str
    org_name: str
    pipeline_ids: list[str] = []
    var_groups_ids: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOProjectProperties(
            node_id=self.id,
            org_id=self.org_id,
            org_name=self.org_name,
            displayname=self.name,
            name=self.name,
            description=self.description,
            visibility=self.visibility,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_PROJECT])

    @property
    def edges(self):
        yield Edge(
            properties=ADOEdgeProperties(),
            kind=ek.CONTAINS,
            start=EdgePath(value=self.as_node.org_id, match_by="id"),
            end=EdgePath(value=self.as_node.id,match_by="id")
        )
        for pid in self.pipeline_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.CONTAINS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=pid, match_by="id"),
            )
        for vid in self.var_groups_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.CONTAINS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=vid, match_by="id"),
            )
