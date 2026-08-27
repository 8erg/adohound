from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOFeedProperties(ADONodeProperties):
    upstream_sources: str

@app.asset(
    node=NodeDef(
        kind=nk.ADO_FEED,
        description="Azure DevOps feed",
        icon="",
        properties=ADOFeedProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_ORG, end=nk.ADO_FEED, kind=ek.CONTAINS, description="ORG contains Feed"),
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_FEED, kind=ek.CONTAINS, description="ORG contains Feed"),
    ],
)
class ADOFeed(BaseAsset):
    id: str
    name: str
    feed_id: str
    org_name: str
    upstream_sources: str
    project_id: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOFeedProperties(
            node_id=self.id,
            name=self.name,
            displayname=self.name,
            upstream_sources=self.upstream_sources,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_FEED])

    @property
    def edges(self):
        if self.project_id:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.CONTAINS,
                start=EdgePath(value=self._lookup.find_project_by_project_id(self.project_id), match_by="id"),
                end=EdgePath(value=self.as_node.id, match_by="id"),
            )
        else:
            yield Edge(
                properties=ADOEdgeProperties(),
                kind=ek.CONTAINS,
                start=ConditionalEdgePath(
                    kind=nk.ADO_ORG,
                    property_matchers=[PropertyMatch(key="displayname", value=self.org_name)]
                ),
                end=EdgePath(value=self.as_node.id,match_by="id")
            )