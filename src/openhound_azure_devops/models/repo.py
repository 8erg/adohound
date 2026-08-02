from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch
from dataclasses import dataclass
from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADORepoProperties(ADONodeProperties):
    #is_deleted: str
    name: str
    is_disabled: str
    is_in_maintenance: str

@app.asset(
    node=NodeDef(
        kind=nk.ADO_REPO,
        description="Azure DevOps Repo",
        icon="folder",
        properties=ADORepoProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_REPO, kind=ek.CONTAINS, description="Project contains repo")
    ],
)
class ADORepo(BaseAsset):
    id: str = ""
    name: str = ""
    repo_id: str = ""
    #is_deleted: str
    project_id: str = ""
    is_disabled: str = ""
    is_in_maintenance: str = ""

    @property
    def as_node(self) -> ADONode:
        properties = ADORepoProperties(
            node_id=self.id,
            displayname=self.name,
            name=self.name,
           # is_deleted=self.is_deleted,
            is_disabled=self.is_disabled,
            is_in_maintenance=self.is_in_maintenance,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_REPO])

    @property
    def edges(self):
        yield Edge(
            properties=ADOEdgeProperties(), 
            kind=ek.CONTAINS,
            start=EdgePath(value=self._lookup.find_project_by_project_id(self.project_id), match_by="id"),
            end=EdgePath(value=self.as_node.id, match_by="id"),
        )
