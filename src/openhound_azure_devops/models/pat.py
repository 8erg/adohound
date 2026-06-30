from openhound.core.asset import BaseAsset, NodeDef

from dataclasses import dataclass

from openhound_azure_devops.graph import ADONode, ADONodeProperties
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOPatProperties(ADONodeProperties):
    """Properties for a service hooks node.

    Attributes:
        name: The token name
        valideTo: The token expiration date
        targetAccounts: The organizations for which the token is valid; 
                        null if the token applies to all of the user's accessible organizations
    """
    name: str
    valideTo: str
    targetAccounts: list[str]


@app.asset(
    node=NodeDef(
        kind=nk.ADO_PAT,
        description="Azure DevOps PAT",
        icon="webhook",
        properties=ADOPatProperties,
    ),
)
class ADOPat(BaseAsset):
    id: str
    valideTo: str
    targetAccounts: list[str]
    org_id: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOPatProperties(
            node_id=self.id,
            name=self.name,
            valideTo=self.valideTo,
            targetAccounts=self.targetAccounts,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_PAT])
