from openhound.core.asset import BaseAsset, NodeDef

from dataclasses import dataclass

from openhound_azure_devops.graph import ADONode, ADONodeProperties
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOAgentProperties(ADONodeProperties):
    """Properties for an Azure DevOps agent node.

    Attributes:
        name: The agent name.
        version: The agent version.
        status: The agent status (e.g., online, offline).
    """
    name: str
    version: str | None = None
    status: str | None = None


@app.asset(
    node=NodeDef(
        kind=nk.ADO_AGENT,
        description="Azure DevOps pipeline agent",
        icon="terminal",
        properties=ADOAgentProperties,
    ),
)
class ADOAgent(BaseAsset):
    id: str
    name: str
    version: str | None = None
    status: str | None = None
    org_id: str
    org_name: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOAgentProperties(
            node_id=self.id,
            org_id=self.org_id,
            org_name=self.org_name,
            name=self.name,
            version=self.version,
            status=self.status,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_AGENT])
