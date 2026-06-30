from openhound.core.asset import BaseAsset, NodeDef

from dataclasses import dataclass

from openhound_azure_devops.graph import ADONode, ADONodeProperties
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ServiceHooksProperties(ADONodeProperties):
    """Properties for a service hooks node.

    Attributes:
        name: The service hooks name.
        consumer: The service hooks consumer.
    """
    name: str
    consumer: str | None = None


@app.asset(
    node=NodeDef(
        kind=nk.SERVICE_HOOKS,
        description="Azure DevOps service hooks",
        icon="webhook",
        properties=ServiceHooksProperties,
    ),
)
class ADOServiceHooks(BaseAsset):
    id: str
    name: str
    consumer: str | None = None
    org_id: str

    @property
    def as_node(self) -> ADONode:
        properties = ServiceHooksProperties(
            node_id=self.id,
            name=self.name,
            consumer=self.consumer,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.SERVICE_HOOKS])
