from openhound.core.asset import BaseAsset, NodeDef

from dataclasses import dataclass

from openhound_azure_devops.graph import ADONode, ADONodeProperties
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOVariableGroupProperties(ADONodeProperties):
    """Properties for an Azure DevOps variable group / library node.

    Attributes:
        name: The variable group name.
        description: The variable group description.
    """
    name: str
    description: str
    created_on: str
    modified_on: str
    org_name: str
    variable_type: str
    #variables: list[str]


@app.asset(
    node=NodeDef(
        kind=nk.ADO_VARIABLEGROUP,
        description="Azure DevOps variable group",
        icon="box-archive",
        properties=ADOVariableGroupProperties,
    ),
)
class ADOVariableGroup(BaseAsset):
    id: str
    name: str
    org_id: str
    org_name: str
    description: str
    created_on: str
    modified_on: str
    variable_type: str
    #variables: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOVariableGroupProperties(
            node_id=self.id,
            org_id=self.org_id,
            org_name=self.org_name,
            name=self.name,
            displayname=self.name,
            description=self.description,
            created_on=self.created_on,
            modified_on=self.modified_on,
            variable_type=self.variable_type,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_VARIABLEGROUP])

    @property
    def edges(self):
        yield from ()