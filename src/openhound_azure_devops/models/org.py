from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOOrgProperties(ADONodeProperties):
    """Properties for an Azure DevOps organization node.

    Attributes:
        name: The organization name.
        description: The organization description.
    """
    name: str
    description: str 


@app.asset(
    node=NodeDef(
        kind=nk.ADO_ORG,
        description="Azure DevOps organization",
        icon="building",
        properties=ADOOrgProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_ORG, end=nk.ADO_USER, kind=ek.HAS, description="Organization has user"),
        EdgeDef(start=nk.ADO_ORG, end=nk.ADO_GROUP, kind=ek.HAS, description="Organization has group"),
        EdgeDef(start=nk.ADO_ORG, end=nk.ADO_PROJECT, kind=ek.HAS, description="Organization has project"),
        EdgeDef(start=nk.ADO_ORG, end=nk.ADO_EXTENSION, kind=ek.HAS, description="Organization has extension"),
        EdgeDef(start=nk.ADO_ORG, end=nk.ADO_EXTERNALIDENTITY, kind=ek.LINKED, description="Organization linked to external identity"),
    ],
)
class ADOOrg(BaseAsset):
    id: str
    name: str
    description: str 
    user_ids: list[str] = []
    group_ids: list[str] = []
    project_ids: list[str] = []
    extension_ids: list[str] = []
    external_identity_ids: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOOrgProperties(
            node_id=self.id,
            name=self.name,
            displayname=self.name,
            environmentid=self._extras["environmentid"],
            description=self.description
        )
        return ADONode(properties=properties, kinds=[nk.ADO_ORG])

    @property
    def edges(self):
        for uid in self.user_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=uid, match_by="id"),
            )
        for gid in self.group_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=gid, match_by="id"),
            )
        for pid in self.project_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=pid, match_by="id"),
            )
        for eid in self.extension_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.HAS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=eid, match_by="id"),
            )
        for eid in self.external_identity_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.LINKED,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.ADO_EXTERNALIDENTITY,
                    property_matchers=[PropertyMatch(key="node_id", value=eid)],
                ),
            )
