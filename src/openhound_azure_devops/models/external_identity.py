from openhound.core.asset import BaseAsset, NodeDef

from dataclasses import dataclass

from openhound_azure_devops.graph import ADONode, ADONodeProperties
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOExternalIdentityProperties(ADONodeProperties):
    """Properties for an Azure DevOps external identity node.

    Attributes:
        display_name: The display name of the external identity.
        issuer: The identity issuer (e.g., AAD, MSA).
    """
    display_name: str
    issuer: str | None = None


@app.asset(
    node=NodeDef(
        kind=nk.ADO_EXTERNALIDENTITY,
        description="Azure DevOps external identity (AAD/MSA)",
        icon="user-check",
        properties=ADOExternalIdentityProperties,
    ),
)
class ADOExternalIdentity(BaseAsset):
    id: str
    display_name: str
    issuer: str | None = None
    org_id: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOExternalIdentityProperties(
            node_id=self.id,
            display_name=self.display_name,
            issuer=self.issuer,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_EXTERNALIDENTITY])
