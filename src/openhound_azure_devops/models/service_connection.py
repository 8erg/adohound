from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOServiceConnectionProperties(ADONodeProperties):
    """Properties for an Azure DevOps project node.

    Attributes:
        name: The project name.
        description: The project description.
        visibility: The project visibility (public or private).
    """
    sc_type: str
    creation_date: str
    is_disabled: str
    auth_scheme: str

@app.asset(
    node=NodeDef(
        kind=nk.ADO_SERVICE_CONNECTION,
        description="Azure DevOps Service Connection",
        icon="folder",
        properties=ADOServiceConnectionProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_SERVICE_CONNECTION, kind=ek.CONTAINS, description="Project contains service connection"),
        EdgeDef(start=nk.ADO_SERVICE_CONNECTION, end=nk.AZ_SERVICE_PRINCIPAL, kind=ek.LINKED_TO, description="Service Connection is linked to an azure service principal")
    ],
)
class ADOServiceConnection(BaseAsset):
    id: str
    name: str
    org_id: str
    sc_type: str
    org_name: str
    creation_date: str
    is_disabled: str
    project_id: str = ""
    sp_id: str = ""
    auth_scheme: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOServiceConnectionProperties(
            node_id=self.id,
            org_id=self.org_id,
            org_name=self.org_name,
            displayname=self.name,
            name=self.name,
            sc_type=self.sc_type,
            auth_scheme=self.auth_scheme,
            creation_date=self.creation_date,
            is_disabled=self.is_disabled,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_SERVICE_CONNECTION])

    @property
    def edges(self):

        #if sp_id:
        #    yield Edge(
        #        properties=ADOEdgeProperties(),
        #        kind=ek.LINKED_TO,
        #        start=EdgePath(value=self.as_node.id, match_by="id"),
        #        end=ConditionalEdgePath(
        #            kind=nk.AZ_SERVICE_PRINCIPAL,
        #            property_matchers=[PropertyMatch(key="id", value=self.sp_id)]
        #        )
        #    )
        yield Edge(properties=ADOEdgeProperties(), 
            kind=ek.CONTAINS,
            start=EdgePath(value=self.project_id, match_by="id"),
            end=EdgePath(value=self.as_node.id, match_by="id"),
        )
