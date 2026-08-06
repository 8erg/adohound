from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import  Edge, EdgePath
from dataclasses import dataclass
from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOBranchPolicyProperties(ADONodeProperties):
    ref_name: str
    policy_type: str
    is_enabled: str
    is_blocking: str
    is_deleted: str
    is_enterprised_managed: str
    #settings: str

@app.asset(
    node=NodeDef(
        kind=nk.ADO_BRANCH_POLICY,
        description="Azure DevOps Branch Policy",
        icon="",
        properties=ADOBranchPolicyProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_BRANCH, end=nk.ADO_BRANCH_POLICY, kind=ek.HAS_BRANCH_POLICY, description="Branch has policy"),
        EdgeDef(start=nk.ADO_BRANCH_POLICY, end=nk.ADO_BRANCH_POLICY, kind=ek.BRANCH_POLICY_APPLIED_ON_ALL_REPOS, description="Branch policies applied on all repos in project"),
        #EdgeDef(start=nk.ADO_USER, end=nk.ADO_BRANCH_POLICY, kind=ek.IS_A_REQUIRED_REVIEWER_OF_PR, description="User is a required reviewer of branch"),

    ],
)
class ADOBranchPolicy(BaseAsset):
    id: str 
    ref_name: str
    policy_type: str
    is_enabled: str
    is_blocking: str
    is_deleted: str
    is_enterprised_managed: str
    project_id: str
    repo_id: str
    requiered_reviewers: list

    @property
    def as_node(self) -> ADONode:
        properties = ADOBranchPolicyProperties(
            node_id=self.id,
            displayname=f"POLICY-{self.policy_type}",
            name=f"POLICY-{self.policy_type}",
            ref_name=self.ref_name,
            policy_type=self.policy_type,
            is_enabled=self.is_enabled,
            is_blocking=self.is_blocking,
            is_deleted=self.is_deleted,
            is_enterprised_managed=self.is_enterprised_managed,
            environmentid=self._extras["environmentid"]
        )
        return ADONode(properties=properties, kinds=[nk.ADO_BRANCH_POLICY])

    @property
    def edges(self):
        yield Edge(
            properties=ADOEdgeProperties(), 
            kind=ek.HAS_BRANCH,
            start=EdgePath(value=self._lookup.find_repo_by_repo_id(self.repo_id), match_by="id"),
            end=EdgePath(value=self.as_node.id, match_by="id"),
        )
        if self.project_id:
            yield Edge(
                properties=ADOEdgeProperties(), 
                kind=ek.BRANCH_POLICY_APPLIED_ON_ALL_REPOS,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=self._lookup.find_project_by_project_id(self.project_id), match_by="id"),
            )
        #if self.requiered_reviewers:
        #    yield Edge(
        #        properties=ADOEdgeProperties(), 
        #        kind=ek.HAS_BRANCH_POLICY,
        #        start=EdgePath(value=self._lookup.find_branch_by_repo_id_and_name(self.repo_id,self.ref_name), match_by="id"),
        #        end=EdgePath(value=self.as_node.id, match_by="id"),
        #    )

