from openhound.core.asset import BaseAsset, NodeDef

from dataclasses import dataclass

from openhound_azure_devops.graph import ADONode, ADONodeProperties
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADORepoProperties(ADONodeProperties):
    """Properties for an Azure DevOps repository node.

    Attributes:
        name: The repository name.
        remote_url: The remote URL of the repository.
        default_branch: The default branch name.
    """
    name: str
    remote_url: str | None = None
    default_branch: str | None = None


@app.asset(
    node=NodeDef(
        kind=nk.ADO_REPO,
        description="Azure DevOps repository",
        icon="code-branch",
        properties=ADORepoProperties,
    ),
)
class ADORepo(BaseAsset):
    id: str
    name: str
    remote_url: str | None = None
    default_branch: str | None = None
    org_id: str

    @property
    def as_node(self) -> ADONode:
        properties = ADORepoProperties(
            node_id=self.id,
            name=self.name,
            remote_url=self.remote_url,
            default_branch=self.default_branch,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_REPO])
