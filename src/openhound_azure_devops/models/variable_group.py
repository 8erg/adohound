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
    description: str | None = None


@app.asset(
    node=NodeDef(
        kind=nk.ADO_VARIABLEGROUP,
        description="Azure DevOps variable group",
        icon="archive",
        properties=ADOVariableGroupProperties,
    ),
)
class ADOVariableGroup(BaseAsset):
    id: str
    name: str
    description: str
    org_id: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOVariableGroupProperties(
            node_id=self.id,
            name=self.name,
            description=self.description,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_VARIABLEGROUP])
