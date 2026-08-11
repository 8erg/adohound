from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch
from dataclasses import dataclass
from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOVariableGroupProperties(ADONodeProperties):
    name: str
    description: str
    created_on: str
    modified_on: str
    variable_type: str
    nbr_variables: str
    #variables: str


@app.asset(
    node=NodeDef(
        kind=nk.ADO_VARIABLEGROUP,
        description="Azure DevOps variable group",
        icon="box-archive",
        properties=ADOVariableGroupProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_PIPELINE, end=nk.ADO_VARIABLEGROUP, kind=ek.CAN_USE, description="Pipeline can use variable group"),
    ]
)
class ADOVariableGroup(BaseAsset):
    id: str
    name: str
    org_name: str
    description: str
    created_on: str
    modified_on: str
    variable_type: str
    variables: dict
    nbr_variables: str
    authorized_pipelines: list

    @property
    def as_node(self) -> ADONode:
        properties = ADOVariableGroupProperties(
            node_id=self.id,
            name=self.name,
            displayname=self.name,
            description=self.description,
            created_on=self.created_on,
            modified_on=self.modified_on,
            variable_type=self.variable_type,
            nbr_variables=self.nbr_variables,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_VARIABLEGROUP])

    @property
    def edges(self):
        if self.authorized_pipelines:
            for pid in self.authorized_pipelines:
                yield Edge(properties=ADOEdgeProperties(), 
                    kind=ek.CAN_USE,
                    start=EdgePath(value=self._lookup.find_pipeline_by_pipeline_id(pid), match_by="id"),
                    end=EdgePath(value=self.as_node.id, match_by="id"),
                )