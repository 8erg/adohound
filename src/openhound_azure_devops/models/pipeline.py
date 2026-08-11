from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app


@dataclass(kw_only=True)
class ADOPipelineProperties(ADONodeProperties):
    name: str
    folder: str = ""
    pipeline_type: str
    queueStatus: str = ""


@app.asset(
    node=NodeDef(
        kind=nk.ADO_PIPELINE,
        description="Azure DevOps pipeline",
        icon="bolt",
        properties=ADOPipelineProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_PROJECT, end=nk.ADO_PIPELINE, kind=ek.CONTAINS, description="Project contains pipeline"),
        EdgeDef(start=nk.ADO_PIPELINE, end=nk.ADO_REPO, kind=ek.RUNS_WITH_REPO, description="Pipeline runs with repo"),
        EdgeDef(start=nk.ADO_PIPELINE, end=nk.ADO_AGENTPOOL, kind=ek.RUNS_IN_POOL, description="Pipeline runs on agent pool"),
        EdgeDef(start=nk.ADO_PIPELINE, end=nk.ADO_BRANCH, kind=ek.TRIGGERED_BY_BRANCH, description="Pipeline is triggered by branch"),
    ],
)
class ADOPipeline(BaseAsset):
    id: str
    name: str
    pipeline_id: str
    pipeline_type: str
    queueStatus: str = ""
    ap_name: str
    repo_id: str
    project_id: str
    trigger_branch_names: list[str] = []

    @property
    def as_node(self) -> ADONode:
        properties = ADOPipelineProperties(
            node_id=self.id,
            displayname=self.name,
            name=self.name,
            pipeline_type=self.pipeline_type,
            queueStatus=self.queueStatus,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_PIPELINE])

    @property
    def edges(self):
        repo_node_id = self._lookup.find_repo_by_repo_id(self.repo_id)
        if repo_node_id:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.RUNS_WITH_REPO,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=repo_node_id, match_by="id"),
            )
        project_node_id = self._lookup.find_project_by_project_id(self.project_id)
        if project_node_id:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.CONTAINS,
                start=EdgePath(value=project_node_id, match_by="id"),
                end=EdgePath(value=self.as_node.id, match_by="id"),
            )
        agent_pool_id = self._lookup.find_ap_by_name(self.ap_name) if self.ap_name else None
        if agent_pool_id:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.RUNS_IN_POOL,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=EdgePath(value=agent_pool_id, match_by="id"),
            )

        if self.trigger_branch_names:
            for branch_name in self.trigger_branch_names:
                branch_id = self._lookup.find_branch_by_repo_id_and_name(self.repo_id, f"refs/heads/{branch_name}")
                if branch_id:
                    yield Edge(properties=ADOEdgeProperties(), 
                        kind=ek.TRIGGERED_BY_BRANCH,
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=branch_id, match_by="id"),
                    )
