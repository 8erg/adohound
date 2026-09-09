from openhound.core.asset import BaseAsset, EdgeDef, NodeDef
from openhound.core.models.entries_dataclass import ConditionalEdgePath, Edge, EdgePath, PropertyMatch

from dataclasses import dataclass

from openhound_azure_devops.graph import ADOEdgeProperties, ADONode, ADONodeProperties
from openhound_azure_devops.kinds import edges as ek
from openhound_azure_devops.kinds import nodes as nk
from openhound_azure_devops.main import app
from openhound_azure_devops.utils.util import map_permissions_to_edges,is_uuid

@dataclass(kw_only=True)
class ADOUserProperties(ADONodeProperties):
    subject_kind: str
    identity_descriptor: str
    security_descriptor: str

@app.asset(
    node=NodeDef(
        kind=nk.ADO_USER,
        description="Azure DevOps user",
        icon="",
        properties=ADOUserProperties,
    ),
    edges=[
        EdgeDef(start=nk.ADO_ORG, end=nk.ADO_USER, kind=ek.CONTAINS, description="ORG contains user"),
        EdgeDef(start=nk.ADO_USER, end=nk.AZ_USER, kind=ek.LINKED_TO, description="User is linked to AZUser"),
        EdgeDef(start=nk.AZ_USER, end=nk.ADO_USER, kind=ek.LINKED_TO, description="AZUser is linked to User"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_UPDATE_VISIBILITY, description="User can update visibility of the project"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_MANAGE_PROP, description="User can manage properties of the project"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_EDIT_INFO, description="User can edit project information"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_ADMINISTER_BUILD, description="User can administer a build in the project"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_START_BUILD, description="User can start a build in the project"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.CAN_VIEW_IDENTITY_INFO, description="User can view group identity info"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_ORG, kind=ek.CAN_VIEW_COLLECTION_INFO, description="User can view collections of org"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_ORG, kind=ek.CAN_EDIT_COLLECTION_INFO, description="User can edit collection of org"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_ORG, kind=ek.CAN_CREATE_PROJECTS, description="User can create projects in the org"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_ORG, kind=ek.CAN_ALTER_TRACE, description="User can alter trace setting in the org"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_ORG, kind=ek.CAN_MANAGE_ENTERPRISE_POLICIES, description="User can manage enterprise policies in th org"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_ORG, kind=ek.CAN_MANAGE_PROCESS_TEMPLATE, description="User can manage process template in the org"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.CAN_VIEW_IDENTITY_INFO, description="User can view group identity info"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.CAN_EDIT_IDENTITY_INFO, description="User can edit group identity"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.CAN_MANAGE_GROUP_MEMBERSHIP, description="User can manage group membership"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_GROUP, kind=ek.CAN_CREATE_IDENTITY_SCOPES, description="User can create identity scope"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PIPELINE, kind=ek.CAN_EDIT_BUILD_DEFINITION, description="User can edit pipeline"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PIPELINE, kind=ek.CAN_ADMINISTER_BUILD_PERMISSIONS, description="User can administer pipeline permissions"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PIPELINE, kind=ek.CAN_QUEUE_BUILDS, description="User can queue pipelines"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_CREATE_BUILD_PIPELINE, description="User can create build pipeline"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PIPELINE, kind=ek.CAN_BYPASS_BUILD_POLICY, description="User can bypass pipeline policies"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_VARIABLEGROUP, kind=ek.CAN_ADMINISTER_LIBRARY_ITEM, description="User can administer variable group"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_VARIABLEGROUP, kind=ek.CAN_USE_LIBRARY_ITEM, description="User can use variable group"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_VARIABLEGROUP, kind=ek.CAN_VIEW_LIBRARY_ITEM, description="User can view variable group"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_VARIABLEGROUP, kind=ek.CAN_VIEW_LIBRARY_ITEM_SECRETS, description="User can view variable group secrets"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_VARIABLEGROUP, kind=ek.OWNS_LIBRARY_ITEM, description="User owns variable group"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_CREATE_LIBRARY_ITEM, description="User can create variable group"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_REPO, kind=ek.CAN_READ_REPO, description="User can read repo"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_REPO, kind=ek.CAN_CONTRIBUTE, description="User can contribute on repo"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_REPO, kind=ek.CAN_CREATE_BRANCH, description="User can create a branch in repo"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_REPO, kind=ek.CAN_EDIT_BRANCH_POLICIES, description="User can edit branch policies of repo"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_REPO, kind=ek.CAN_REMOVE_OTHERS_LOCKS, description="User can remove others locks of repo"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_REPO, kind=ek.CAN_MANAGE_BRANCH_PERMISSIONS, description="User manage branch permissions of repo"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_REPO, kind=ek.CAN_CONTRIBUTE_TO_PULL_REQUEST, description="User can contribute to pull request in repo"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_REPO, kind=ek.CAN_MANAGE_BRANCH_SETTINGS, description="User can manage branch settings of repo"),  
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_SERVICE_CONNECTION, kind=ek.CAN_USE_SERVICE_CONNECTION, description="User can use service connection"),     
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_SERVICE_CONNECTION, kind=ek.CAN_ADMINISTER_SERVICE_CONNECTION, description="User can administer service connection"),   
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_SERVICE_CONNECTION, kind=ek.CAN_VIEW_SERVICE_CONNECTION, description="User can view service connection"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_PROJECT, kind=ek.CAN_CREATE_SERVICE_CONNECTION, description="User can create a service connection"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_AGENTPOOL, kind=ek.CAN_VIEW, description="User can view an agent pool"),   
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_AGENTPOOL, kind=ek.CAN_MANAGE, description="User can manage an agent pool"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_AGENTPOOL, kind=ek.CAN_ADMINISTER, description="User can administer an agent pool"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_AGENT_QUEUE, kind=ek.CAN_VIEW, description="User can view an agent queue"),   
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_AGENT_QUEUE, kind=ek.CAN_MANAGE, description="User can manage an agent queue"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_AGENT_QUEUE, kind=ek.CAN_ADMINISTER, description="User can administer an agent queue"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_FEED, kind=ek.CAN_CONTRIBUTE, description="User can contribute to feed"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_FEED, kind=ek.CAN_ADMINISTER, description="User can administer feed"),   
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_FEED, kind=ek.CAN_READ, description="User can read feed"),
        EdgeDef(start=nk.ADO_USER, end=nk.ADO_FEED, kind=ek.CAN_COLLABORATE, description="User can collaborate on feed"),
    ],  
)
class ADOUser(BaseAsset):
    id: str
    org_name: str
    display_name: str
    subject_kind: str
    principal_name: str
    identity_descriptor: str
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
        properties = ADOUserProperties(
            node_id=self.id,
            name=self.display_name if is_uuid(self.principal_name) else self.principal_name, 
            subject_kind=self.subject_kind,
            security_descriptor=self.security_descriptor,
            identity_descriptor=self.identity_descriptor,
            displayname=self.display_name,
            environmentid=self._extras["environmentid"],
        )
        return ADONode(properties=properties, kinds=[nk.ADO_USER])

    @property
    def edges(self):
        yield Edge(
            properties=ADOEdgeProperties(),
            kind=ek.CONTAINS,
            start=ConditionalEdgePath(
                kind=nk.ADO_ORG,
                property_matchers=[PropertyMatch(key="displayname", value=self.org_name)]
            ),
            end=EdgePath(value=self.as_node.id,match_by="id")
        )
        if self.security_descriptor.split(".")[0] == "aad":
            yield Edge(
                properties=ADOEdgeProperties(),
                kind=ek.LINKED_TO,
                start=EdgePath(value=self.as_node.id, match_by="id"),
                end=ConditionalEdgePath(
                    kind=nk.AZ_USER,
                    property_matchers=[PropertyMatch(key="userprincipalname", value=self.principal_name)]
                )
            )
            yield Edge(
                properties=ADOEdgeProperties(),
                kind=ek.LINKED_TO,
                start=ConditionalEdgePath(
                    kind=nk.AZ_USER,
                    property_matchers=[PropertyMatch(key="userprincipalname", value=self.principal_name)]
                ),
                end=EdgePath(value=self.as_node.id, match_by="id")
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