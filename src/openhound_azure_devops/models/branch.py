from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import  Edge, EdgePath
from dataclasses import dataclass
from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOBranchProperties(ADONodeProperties):
    name: str

@app.asset(
    node=NodeDef(
        kind=nk.ADO_BRANCH,
        description="Azure DevOps Branch",
        icon="",
        properties=ADOBranchProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_BRANCH, kind=ek.HAS_BRANCH, description="Repo has branch")
    ],
)
class ADOBranch(BaseAsset):
    id: str 
    name: str 
    repo_id: str 
    project_id: str

    @property
    def as_node(self) -> ADONode:
        properties = ADOBranchProperties(
            node_id=self.id,
            displayname=self.name,
            name=self.name,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_BRANCH])

    @property
    def edges(self):
        yield Edge(
            properties=ADOEdgeProperties(), 
            kind=ek.HAS_BRANCH,
            start=EdgePath(value=self._lookup.find_repo_by_repo_id(self.repo_id), match_by="id"),
            end=EdgePath(value=self.as_node.id, match_by="id"),
        )
