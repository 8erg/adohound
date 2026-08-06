from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOServiceConnectionProperties(ADONodeProperties):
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
        EdgeDef(start=nk.ADO_PIPELINE, end=nk.ADO_SERVICE_CONNECTION, kind=ek.CAN_USE, description="Pipeline can use service connection"),
        EdgeDef(start=nk.ADO_SERVICE_CONNECTION, end=nk.AZ_APP, kind=ek.LINKED_TO, description="Service Connection is linked to an azure service principal")
    ],
)
class ADOServiceConnection(BaseAsset):
    id: str
    name: str
    sc_type: str
    org_name: str
    creation_date: str
    is_disabled: str
    sp_id: str = ""
    auth_scheme: str
    project_ids: list [str] = []
    authorized_pipelines: list

    @property
    def as_node(self) -> ADONode:
        properties = ADOServiceConnectionProperties(
            node_id=self.id,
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
        if self.sp_id:
            yield Edge(
                properties=ADOEdgeProperties(),
                kind=ek.LINKED_TO,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=self.sp_id, match_by="id")
            )
        for project_id in self.project_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.CAN_USE,
                start=EdgePath(value=project_id, match_by="id"),
                end=EdgePath(value=self.as_node.id, match_by="id"),
            )
        for pid in self.authorized_pipelines:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.CAN_USE,
                start=EdgePath(value=self._lookup.find_pipeline_by_pipeline_id(pid), match_by="id"),
                end=EdgePath(value=self.as_node.id, match_by="id"),
            )
