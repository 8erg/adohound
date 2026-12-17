from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app
from openhound_azure_devops.utils.util import map_permissions_to_edges


@dataclass(kw_only=True)
class ADOGroupProperties(ADONodeProperties):
    domain: str
    group_type: str
    principal_name: str
    description: str | None = None
    security_descriptor: str
    identity_descriptor: str
    special_type: str


@app.asset(
    node=NodeDef(
        kind=nk.ADO_GROUP,
        description="Azure DevOps group",
        icon="",
        properties=ADOGroupProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_ORG, end=nk.ADO_GROUP, kind=ek.CONTAINS, description="ORG contains group"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_GROUP, kind=ek.MEMBER_OF, description="Group is member of group"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.MEMBER_OF, description="User is member of group"),
        EdgeDef(start=nk.ADO_SERVICE_PRINCIPAL, end=nk.ADO_GROUP, kind=ek.MEMBER_OF, description="Service Principal is member of group"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.AZ_GROUP, kind=ek.LINKED_TO, description="Group is linked to AZGroup"),
        EdgeDef(start=nk.AZ_GROUP, end=nk.ADO_GROUP, kind=ek.LINKED_TO, description="AZGroup is linked to Group"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PROJECT, kind=ek.BELONGS, description="Group belongs to project"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PROJECT, kind=ek.CAN_MANAGE_PROP, description="Group can manage properties of the project"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PROJECT, kind=ek.CAN_EDIT_INFO, description="Group can edit project information"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PROJECT, kind=ek.CAN_ADMINISTER_BUILD, description="Group can administer a build in the project"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PROJECT, kind=ek.CAN_START_BUILD, description="Group can start a build in the project"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_ORG, kind=ek.CAN_VIEW_COLLECTION_INFO, description="Group can view collections of org"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_ORG, kind=ek.CAN_EDIT_COLLECTION_INFO, description="Group can edit collection of org"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_ORG, kind=ek.CAN_CREATE_PROJECTS, description="Group can create projects in the org"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_ORG, kind=ek.CAN_ALTER_TRACE, description="Group can alter trace setting in the org"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_ORG, kind=ek.CAN_MANAGE_ENTERPRISE_POLICIES, description="Group can manage enterprise policies in th org"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_ORG, kind=ek.CAN_MANAGE_PROCESS_TEMPLATE, description="Group can manage process template in the org"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_GROUP, kind=ek.CAN_VIEW_IDENTITY_INFO, description="Group can view group identity info"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_GROUP, kind=ek.CAN_EDIT_IDENTITY_INFO, description="Group can edit group identity"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_GROUP, kind=ek.CAN_MANAGE_GROUP_MEMBERSHIP, description="Group can manage group membership"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_GROUP, kind=ek.CAN_CREATE_IDENTITY_SCOPES, description="Group can create identity scope"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PIPELINE, kind=ek.CAN_EDIT_BUILD_DEFINITION, description="Group can edit pipeline"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PIPELINE, kind=ek.CAN_ADMINISTER_BUILD_PERMISSIONS, description="Group can administer pipeline permissions"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PIPELINE, kind=ek.CAN_QUEUE_BUILDS, description="Group can queue pipelines"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PROJECT, kind=ek.CAN_CREATE_BUILD_PIPELINE, description="Group can create build pipeline"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PIPELINE, kind=ek.CAN_BYPASS_BUILD_POLICY, description="Group can bypass pipeline policies"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PROJECT, kind=ek.CAN_CREATE_LIBRARY_ITEM, description="Group can create variable group"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_VARIABLEGROUP, kind=ek.CAN_ADMINISTER_LIBRARY_ITEM, description="Group can administer variable group"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_VARIABLEGROUP, kind=ek.CAN_USE_LIBRARY_ITEM, description="Group can use variable group"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_VARIABLEGROUP, kind=ek.CAN_VIEW_LIBRARY_ITEM, description="Group can view variable group"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_VARIABLEGROUP, kind=ek.CAN_VIEW_LIBRARY_ITEM_SECRETS, description="Group can view variable group secrets"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_VARIABLEGROUP, kind=ek.OWNS_LIBRARY_ITEM, description="Group owns variable group"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_REPO, kind=ek.CAN_READ_REPO, description="Group can read repo"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_REPO, kind=ek.CAN_CONTRIBUTE, description="Group can contribute on repo"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_REPO, kind=ek.CAN_CREATE_BRANCH, description="Group can create a branch in repo"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_REPO, kind=ek.CAN_EDIT_BRANCH_POLICIES, description="Group can edit branch policies of repo"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_REPO, kind=ek.CAN_REMOVE_OTHERS_LOCKS, description="Group can remove others locks of repo"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_REPO, kind=ek.CAN_MANAGE_BRANCH_PERMISSIONS, description="Group manage branch permissions of repo"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_REPO, kind=ek.CAN_CONTRIBUTE_TO_PULL_REQUEST, description="Group can contribute to pull request in repo"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_REPO, kind=ek.CAN_MANAGE_BRANCH_SETTINGS, description="Group can manage branch settings of repo"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_SERVICE_CONNECTION, kind=ek.CAN_USE_SERVICE_CONNECTION, description="Group can use service connection"),     
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_SERVICE_CONNECTION, kind=ek.CAN_ADMINISTER_SERVICE_CONNECTION, description="Group can administer service connection"),   
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_SERVICE_CONNECTION, kind=ek.CAN_VIEW_SERVICE_CONNECTION, description="Group can view service connection"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_PROJECT, kind=ek.CAN_CREATE_SERVICE_CONNECTION, description="Group can create a service connection"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_AGENTPOOL, kind=ek.CAN_VIEW, description="Group can view an agent pool"),   
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_AGENTPOOL, kind=ek.CAN_MANAGE, description="Group can manage an agent pool"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_AGENTPOOL, kind=ek.CAN_ADMINISTER, description="Group can administer an agent pool"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_AGENT_QUEUE, kind=ek.CAN_VIEW, description="Group can view an agent queue"),   
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_AGENT_QUEUE, kind=ek.CAN_MANAGE, description="Group can manage an agent queue"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_AGENT_QUEUE, kind=ek.CAN_ADMINISTER, description="Group can administer an agent queue"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_FEED, kind=ek.CAN_CONTRIBUTE, description="Group can contribute to feed"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_FEED, kind=ek.CAN_ADMINISTER, description="Group can administer feed"),   
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_FEED, kind=ek.CAN_READ, description="Group can read feed"),
        EdgeDef(start=nk.ADO_GROUP, end=nk.ADO_FEED, kind=ek.CAN_COLLABORATE, description="Group can collaborate on feed"),
    ],
)
class ADOGroup(BaseAsset):
    id: str
    display_name: str
    description: str | None = None
    domain: str
    org_name: str
    group_type: str
    special_type: str
    principal_name: str
    identity_descriptor: str
    group_members_ids: list[str] = []
    user_members_ids: list[str] = []
    sp_members_ids: list[str] = []
    security_descriptor: str
    org_permissions: dict = {}
    project_permissions: dict = {}
    group_permissions: dict = {}
    pipeline_permissions: dict = {}
    vg_permissions: dict = {}
    repo_permissions: dict
    sc_permissions: dict
    ap_permissions: dict
    aq_permissions: dict
    feeds_permissions: dict

    @property
    def as_node(self) -> ADONode:
        properties = ADOGroupProperties(
            node_id=self.id,
            domain=self.domain,
            name=self.display_name,
            group_type=self.group_type,
            displayname=self.display_name,
            principal_name=self.principal_name,
            description=self.description,
            special_type=self.special_type,
            identity_descriptor=self.identity_descriptor,
            security_descriptor=self.security_descriptor,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_GROUP])

    @property
    def edges(self):
        if self.security_descriptor.split(".")[0] == "aadgp":
            yield Edge(
                properties=ADOEdgeProperties(),
                kind=ek.LINKED_TO,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.AZ_GROUP,
                    property_matchers=[PropertyMatch(key="displayname", value=self.display_name.split("\\")[-1])]
                )
            )
            yield Edge(
                properties=ADOEdgeProperties(),
                kind=ek.LINKED_TO,
                start=ConditionalEdgePath(
                    kind=nk.AZ_GROUP,
                    property_matchers=[PropertyMatch(key="displayname", value=self.display_name.split("\\")[-1])]
                ),
                end=EdgePath(value=self.as_node.id, match_by="id"),
            )
        yield Edge(
            properties=ADOEdgeProperties(),
            kind=ek.CONTAINS,
            start=ConditionalEdgePath(
                kind=nk.ADO_ORG,
                property_matchers=[PropertyMatch(key="displayname", value=self.org_name)]
            ),
            end=EdgePath(value=self.as_node.id,match_by="id")
        ) 
        # new edge to map group to project
        yield Edge(
            properties=ADOEdgeProperties(),
            kind=ek.BELONGS,
            start=EdgePath(value=self.as_node.id, match_by="id"),
            end=ConditionalEdgePath(
                kind=nk.ADO_PROJECT,
                property_matchers=[PropertyMatch(key="name", value=self.principal_name.split("\\")[0].strip("[]"))]
            ),
        )
        for gid in self.group_members_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.MEMBER_OF,
                start=EdgePath(value=gid, match_by="id"),
                end=EdgePath(value=self.as_node.id, match_by="id"),
            )
        for sid in self.sp_members_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.MEMBER_OF,
                start=EdgePath(value=sid, match_by="id"),
                end=EdgePath(value=self.as_node.id, match_by="id"),
            )
        for uid in self.user_members_ids:
            yield Edge(properties=ADOEdgeProperties(), 
                kind=ek.MEMBER_OF,
                start=EdgePath(value=uid, match_by="id"),
                end=EdgePath(value=self.as_node.id, match_by="id"),
            )
        for pid,perms in self.project_permissions.items():
            for perm in perms.get("effective_allows",[]):
                edge = map_permissions_to_edges(perm)
                if edge:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=edge,
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=pid,match_by="id")
                    )
        for pid,perms in self.group_permissions.items():
            for perm in perms.get("effective_allows",[]):
                edge = map_permissions_to_edges(perm)
                if edge:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=edge,
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=pid,match_by="id")
                    )
        for oid,perms in self.org_permissions.items():
            for perm in perms.get("effective_allows",[]):
                edge = map_permissions_to_edges(perm)
                if edge:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=edge,
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=oid,match_by="id")
                    )
        for pid,perms in self.pipeline_permissions.items():
            for perm in perms.get("effective_allows",[]):
                edge = map_permissions_to_edges(perm)
                if edge and not edge == ek.CAN_CREATE_BUILD_PIPELINE:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=edge,
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=pid,match_by="id")
                    )
                if edge and edge == ek.CAN_CREATE_BUILD_PIPELINE:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=edge,
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=self._lookup.find_project_by_project_id(perms.get("project_id")),match_by="id")
                    )
        
        for vgid,perms in self.vg_permissions.items():
            for perm in perms.get("effective_allows",[]):
                edge = map_permissions_to_edges(perm)
                if edge and not edge == ek.CAN_CREATE_LIBRARY_ITEM:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=edge,
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=vgid,match_by="id")
                    )
                if edge and edge == ek.CAN_CREATE_LIBRARY_ITEM:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=edge,
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=self._lookup.find_project_by_project_id(perms.get("project_id")),match_by="id")
                    )

        for rid,perms in self.repo_permissions.items():
            for perm in perms.get("effective_allows",[]):
                edge = map_permissions_to_edges(perm)
                if edge:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=edge,
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=rid,match_by="id")
                    )

        for sc_id,perms in self.sc_permissions.items():
            for perm in perms.get("effective_allows",[]):
                edge = map_permissions_to_edges(perm)
                if edge and not edge == ek.CAN_CREATE_SERVICE_CONNECTION:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=edge,
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=sc_id,match_by="id")
                    )
                if edge and edge == ek.CAN_CREATE_SERVICE_CONNECTION:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=edge,
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=self._lookup.find_project_by_project_id(perms.get("project_id")),match_by="id")
                    )
        for ap_id,perms in self.ap_permissions.items():
            for perm in perms.get("effective_allows",[]):
                edge = map_permissions_to_edges(perm)
                if edge:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=edge,
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=ap_id,match_by="id")
                    )
        for aq_id,perms in self.aq_permissions.items():
            for perm in perms.get("effective_allows",[]):
                edge = map_permissions_to_edges(perm)
                if edge:
                    yield Edge(
                        properties=ADOEdgeProperties(),
                        kind=edge,
                        start=EdgePath(value=self.as_node.id, match_by="id"),
                        end=EdgePath(value=aq_id,match_by="id")
                    )
        for f_id,perm in self.feeds_permissions.items():
            edge = map_permissions_to_edges(perm.get("role"))
            if edge:
                yield Edge(
                    properties=ADOEdgeProperties(),
                    kind=edge,
                    start=EdgePath(value=self.as_node.id, match_by="id"),
                    end=EdgePath(value=self._lookup.find_feed_by_feed_id(f_id),match_by="id")
                )