# Azure DevOps REST API — Complete GET Endpoints Catalog

**API Version**: 7.1 (noted otherwise per area)  
**Base URL patterns**:  
- `https://dev.azure.com/{organization}/{project}/_apis/{area}/{resource}?api-version=7.1`  
- `https://vssps.dev.azure.com/{organization}/_apis/` (Graph, Profile)  
- `https://vsaex.dev.azure.com/{organization}/_apis/` (Member Entitlement)  
- `https://vsrm.dev.azure.com/{organization}/{project}/_apis/` (Release)  
- `https://feeds.dev.azure.com/{organization}/_apis/` (Artifacts/Feeds)  
- `https://auditservice.dev.azure.com/{organization}/_apis/` (Audit)  
- `https://extmgmt.dev.azure.com/{organization}/_apis/` (Extensions)  
- `https://app.vssps.visualstudio.com/_apis/` (Profile, Accounts)

---

## 1. Users & Licensing (Member Entitlement Management)

Base: `https://vsaex.dev.azure.com/{organization}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/UserEntitlements?api-version=7.1-preview.3` | Get all user entitlements |
| GET | `/UserEntitlements/{userId}?api-version=7.1-preview.3` | Get user entitlement by ID |
| GET | `/GroupEntitlements/{groupId}?api-version=7.1-preview.1` | Get group entitlement |
| GET | `/GroupEntitlements?api-version=7.1-preview.1` | Get all group entitlements |

---

## 2. Graph (Users, Groups, Memberships)

Base: `https://vssps.dev.azure.com/{organization}/_apis/Graph`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/Users/{userDescriptor}?api-version=7.1-preview.1` | Get a graph user |
| GET | `/Users?api-version=7.1-preview.1` | List graph users |
| GET | `/Groups/{groupDescriptor}?api-version=7.1-preview.1` | Get a graph group |
| GET | `/Groups?api-version=7.1-preview.1` | List graph groups |
| GET | `/Memberships/{subjectDescriptor}?api-version=7.1-preview.1` | List memberships (down) |
| GET | `/Memberships/{subjectDescriptor}/{containerDescriptor}?api-version=7.1-preview.1` | Check membership existence |
| GET | `/StorageKeys/{subjectDescriptor}?api-version=7.1-preview.1` | Get storage key |
| GET | `/Subjects/{subjectDescriptor}?api-version=7.1-preview.1` | Get a graph subject |
| GET | `/ServicePrincipals?api-version=7.1-preview.1` | List service principals |
| GET | `/ServicePrincipals/{subjectDescriptor}?api-version=7.1-preview.1` | Get service principal |

---

## 3. Core (Projects, Teams, Processes)

Base: `https://dev.azure.com/{organization}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/projects?api-version=7.1` | List all team projects |
| GET | `/projects/{projectId}?api-version=7.1` | Get project by ID/name |
| GET | `/projects/{projectId}/properties?api-version=7.1-preview.1` | Get project properties |
| GET | `/teams?api-version=7.1-preview.3` | List all teams (org-wide) |
| GET | `/projects/{projectId}/teams?api-version=7.1-preview.3` | List teams in a project |
| GET | `/projects/{projectId}/teams/{teamId}?api-version=7.1-preview.3` | Get team |
| GET | `/projects/{projectId}/teams/{teamId}/members?api-version=7.1-preview.3` | Get team members |
| GET | `/projects/{projectId}/teams/{teamId}/teamfieldvalues?api-version=7.1-preview.1` | Get team field values |

---

## 4. Agent Pools & Agents (DistributedTask)

Base: `https://dev.azure.com/{organization}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/distributedtask/pools?api-version=7.1-preview.1` | List agent pools |
| GET | `/distributedtask/pools/{poolId}?api-version=7.1-preview.1` | Get agent pool |
| GET | `/distributedtask/pools/{poolId}/agents?api-version=7.1-preview.1` | List agents in pool |
| GET | `/distributedtask/pools/{poolId}/agents/{agentId}?api-version=7.1-preview.1` | Get agent |
| GET | `/distributedtask/pools/{poolId}/agents/{agentId}/executionhistory?api-version=7.1-preview.1` | Get agent execution history |
| GET | `/distributedtask/pools/{poolId}/agents/{agentId}/currentrequests?api-version=7.1-preview.1` | Get agent current requests |
| GET | `/distributedtask/pools/{poolId}/properties?api-version=7.1-preview.1` | Get pool properties |
| GET | `/distributedtask/deploymentgroups?api-version=7.1-preview.1` | List deployment groups |
| GET | `/distributedtask/deploymentgroups/{deploymentGroupId}?api-version=7.1-preview.1` | Get deployment group |
| GET | `/distributedtask/deploymentgroups/{deploymentGroupId}/targets?api-version=7.1-preview.1` | List deployment targets |
| GET | `/distributedtask/deploymentgroups/{deploymentGroupId}/targets/{targetId}?api-version=7.1-preview.1` | Get deployment target |
| GET | `/distributedtask/environments/{environmentId}?api-version=7.1-preview.1` | Get environment |
| GET | `/distributedtask/environments?api-version=7.1-preview.1` | List environments |
| GET | `/distributedtask/environments/{environmentId}/providers?api-version=7.1-preview.1` | Get environment resource providers |

---

## 5. Pipelines (YAML Pipelines)

Base: `https://dev.azure.com/{organization}/{project}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/pipelines?api-version=7.1-preview.1` | List pipelines |
| GET | `/pipelines/{pipelineId}?api-version=7.1-preview.1` | Get pipeline |
| GET | `/pipelines/{pipelineId}/runs?api-version=7.1-preview.1` | List pipeline runs |
| GET | `/pipelines/{pipelineId}/runs/{runId}?api-version=7.1-preview.1` | Get pipeline run |
| GET | `/pipelines/{pipelineId}/runs/{runId}/artifacts?api-version=7.1-preview.1` | Get run artifacts |
| GET | `/pipelines/{pipelineId}/runs/{runId}/logs/{logId}?api-version=7.1-preview.1` | Get run log |

---

## 6. Builds (Build)

Base: `https://dev.azure.com/{organization}/{project}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/build/builds?api-version=7.1` | List builds |
| GET | `/build/builds/{buildId}?api-version=7.1` | Get build |
| GET | `/build/builds/{buildId}/logs?api-version=7.1` | Get build logs |
| GET | `/build/builds/{buildId}/logs/{logId}?api-version=7.1` | Get build log |
| GET | `/build/builds/{buildId}/workitems?api-version=7.1` | Get build work items |
| GET | `/build/builds/{buildId}/changes?api-version=7.1` | Get build changes |
| GET | `/build/builds/{buildId}/artifacts?api-version=7.1` | Get build artifacts |
| GET | `/build/builds/{buildId}/timeline?api-version=7.1` | Get build timeline |
| GET | `/build/definitions?api-version=7.1` | List build definitions |
| GET | `/build/definitions/{definitionId}?api-version=7.1` | Get build definition |
| GET | `/build/definitions/{definitionId}/revisions?api-version=7.1` | Get definition revisions |
| GET | `/build/queues?api-version=7.1` | List agent queues |
| GET | `/build/queues/{queueId}?api-version=7.1` | Get agent queue |
| GET | `/build/controllers?api-version=7.1` | List build controllers (XAML) |
| GET | `/build/controllers/{controllerId}?api-version=7.1` | Get build controller |
| GET | `/build/resources?api-version=7.1` | List build resources |
| GET | `/build/request/{requestId}?api-version=7.1` | Get build request |
| GET | `/build/tags?api-version=7.1` | List build tags (project-level) |

---

## 7. Releases (Release)

Base: `https://vsrm.dev.azure.com/{organization}/{project}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/release/releases?api-version=7.1` | List releases |
| GET | `/release/releases/{releaseId}?api-version=7.1` | Get release |
| GET | `/release/releases/{releaseId}/approvals?api-version=7.1` | Get release approvals |
| GET | `/release/releases/{releaseId}/environments/{environmentId}?api-version=7.1` | Get release environment |
| GET | `/release/releases/{releaseId}/environments/{environmentId}/attempts/{attemptId}/tasks?api-version=7.1` | Get release environment tasks |
| GET | `/release/definitions?api-version=7.1` | List release definitions |
| GET | `/release/definitions/{definitionId}?api-version=7.1` | Get release definition |
| GET | `/release/approvals?api-version=7.1` | List approvals (org-wide) |
| GET | `/release/approvals/{approvalId}?api-version=7.1` | Get approval |
| GET | `/release/deployments?api-version=7.1` | List deployments |
| GET | `/release/deployments/{deploymentId}?api-version=7.1` | Get deployment |
| GET | `/release/releases/{releaseId}/environments/{environmentId}/deployments?api-version=7.1` | List environment deployments |
| GET | `/release/releases/{releaseId}/definitions?api-version=7.1` | Get release definition for release |
| GET | `/release/releases/{releaseId}/environments/{environmentId}/attempts/{attemptId}/logs?api-version=7.1` | Get release logs |
| GET | `/release/manualinterventions/{projectId}/{releaseId}/{environmentId}/{interventionId}?api-version=7.1` | Get manual intervention |
| GET | `/release/manualinterventions/{projectId}/{releaseId}/{environmentId}?api-version=7.1` | List manual interventions |
| GET | `/release/tasks/{taskId}?api-version=7.1` | Get release task |
| GET | `/release/tasks/version?api-version=7.1` | Get release task versions |
| GET | `/release/variables?api-version=7.1` | Get release variable groups |
| GET | `/release/definitions/{definitionId}/revisions?api-version=7.1` | Get release definition revisions |
| GET | `/release/settings?api-version=7.1` | Get release settings |
| GET | `/release/favorites?api-version=7.1` | List release favorites |

---

## 8. Git (Repos)

Base: `https://dev.azure.com/{organization}/{project}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/git/repositories?api-version=7.1` | List repositories |
| GET | `/git/repositories/{repositoryId}?api-version=7.1` | Get repository |
| GET | `/git/repositories/{repositoryId}/refs?api-version=7.1` | List refs |
| GET | `/git/repositories/{repositoryId}/commits?api-version=7.1` | List commits |
| GET | `/git/repositories/{repositoryId}/commits/{commitId}?api-version=7.1` | Get commit |
| GET | `/git/repositories/{repositoryId}/commits/{commitId}/changes?api-version=7.1` | Get commit changes |
| GET | `/git/repositories/{repositoryId}/diffs/commits?api-version=7.1` | Get diff |
| GET | `/git/repositories/{repositoryId}/items?api-version=7.1` | Get item (file) |
| GET | `/git/repositories/{repositoryId}/items/{path}?api-version=7.1` | Get item by path |
| GET | `/git/repositories/{repositoryId}/trees/{sha1}?api-version=7.1` | Get tree |
| GET | `/git/repositories/{repositoryId}/blobs/{sha1}?api-version=7.1` | Get blob |
| GET | `/git/repositories/{repositoryId}/pushes?api-version=7.1` | List pushes |
| GET | `/git/repositories/{repositoryId}/pushes/{pushId}?api-version=7.1` | Get push |
| GET | `/git/repositories/{repositoryId}/branches?api-version=7.1` | List branches |
| GET | `/git/repositories/{repositoryId}/branches/{branchName}?api-version=7.1` | Get branch |
| GET | `/git/repositories/{repositoryId}/merges/{mergeOperationId}?api-version=7.1` | Get merge request |
| GET | `/git/repositories/{repositoryId}/pullrequests?api-version=7.1` | List pull requests |
| GET | `/git/repositories/{repositoryId}/pullrequests/{pullRequestId}?api-version=7.1` | Get pull request |
| GET | `/git/repositories/{repositoryId}/pullrequests/{pullRequestId}/commits?api-version=7.1` | List PR commits |
| GET | `/git/repositories/{repositoryId}/pullrequests/{pullRequestId}/workitems?api-version=7.1` | List PR work items |
| GET | `/git/repositories/{repositoryId}/pullrequests/{pullRequestId}/reviewers?api-version=7.1` | List PR reviewers |
| GET | `/git/repositories/{repositoryId}/pullrequests/{pullRequestId}/iterations?api-version=7.1` | List PR iterations |
| GET | `/git/repositories/{repositoryId}/pullrequests/{pullRequestId}/iterations/{iterationId}?api-version=7.1` | Get PR iteration |
| GET | `/git/repositories/{repositoryId}/pullrequests/{pullRequestId}/iterations/{iterationId}/changes?api-version=7.1` | Get PR iteration changes |
| GET | `/git/repositories/{repositoryId}/pullrequests/{pullRequestId}/labels?api-version=7.1` | List PR labels |
| GET | `/git/repositories/{repositoryId}/pullrequests/{pullRequestId}/statuses?api-version=7.1` | List PR statuses |
| GET | `/git/repositories/{repositoryId}/pullrequests/{pullRequestId}/attachments/{attachmentId}?api-version=7.1` | Get PR attachment |
| GET | `/git/repositories/{repositoryId}/stats/branches?api-version=7.1` | Get branch stats |
| GET | `/git/repositories/{repositoryId}/policy/configurations?api-version=7.1` | List branch policy configurations |
| GET | `/git/repositories/{repositoryId}/refs/{filter}?api-version=7.1` | Get refs by filter |
| GET | `/git/repositories/{repositoryId}/shelvesets?api-version=7.1` | List shelvesets (TFVC) |
| GET | `/git/repositories/{repositoryId}/shelvesets/{shelvesetId}?api-version=7.1` | Get shelveset |
| GET | `/git/repositories/{repositoryId}/shelvesets/{shelvesetId}/changes?api-version=7.1` | Get shelveset changes |
| GET | `/git/repositories/{repositoryId}/shelvesets/{shelvesetId}/workitems?api-version=7.1` | Get shelveset work items |

---

## 9. Work Item Tracking

Base: `https://dev.azure.com/{organization}/{project}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/wit/workitems/{id}?api-version=7.1` | Get work item |
| GET | `/wit/workitems?api-version=7.1` | List work items (batch) |
| GET | `/wit/workitems/{id}/revisions?api-version=7.1` | List work item revisions |
| GET | `/wit/workitems/{id}/revisions/{revisionNumber}?api-version=7.1` | Get work item revision |
| GET | `/wit/workitems/{id}/updates?api-version=7.1` | List work item updates |
| GET | `/wit/workitems/{id}/updates/{updateNumber}?api-version=7.1` | Get work item update |
| GET | `/wit/workitems/{id}/relations?api-version=7.1` | Get work item relations |
| GET | `/wit/workitems/{id}/comments?api-version=7.1` | List work item comments |
| GET | `/wit/workitems/{id}/comments/{commentId}?api-version=7.1` | Get work item comment |
| GET | `/wit/workitems/{id}/attachments/{attachmentId}?api-version=7.1` | Get work item attachment |
| GET | `/wit/queries?api-version=7.1` | List queries |
| GET | `/wit/queries/{queryId}?api-version=7.1` | Get query |
| GET | `/wit/wiql/{queryId}?api-version=7.1` | Run query by ID |
| GET | `/wit/wiql?api-version=7.1` | Run query by WIQL |
| GET | `/wit/workitemtypes?api-version=7.1` | List work item types |
| GET | `/wit/workitemtypes/{workItemTypeName}?api-version=7.1` | Get work item type |
| GET | `/wit/workitemtypes/{workItemTypeName}/states?api-version=7.1` | List work item type states |
| GET | `/wit/workitemtypes/{workItemTypeName}/transitions?api-version=7.1` | List work item type transitions |
| GET | `/wit/fields?api-version=7.1` | List fields |
| GET | `/wit/fields/{fieldName}?api-version=7.1` | Get field |
| GET | `/wit/classificationnodes/{treeStructureGroup}/{path}?api-version=7.1` | Get classification node |
| GET | `/wit/classificationnodes/{treeStructureGroup}?api-version=7.1` | List classification nodes |
| GET | `/wit/iteration/{id}?api-version=7.1` | Get iteration |
| GET | `/wit/tags?api-version=7.1` | List tags |
| GET | `/wit/tags/{tagId}?api-version=7.1` | Get tag |
| GET | `/wit/templates?api-version=7.1` | List templates |
| GET | `/wit/templates/{templateId}?api-version=7.1` | Get template |
| GET | `/wit/reporting/workitemrevisions?api-version=7.1` | Get work item revisions (data svc) |
| GET | `/wit/reporting/worktypelinkrevisions?api-version=7.1` | Get work type link revisions |
| GET | `/wit/reporting/worklinkrevisions?api-version=7.1` | Get work link revisions |
| GET | `/wit/artifacts?api-version=7.1` | Get artifact URIs |

---

## 10. Test

Base: `https://dev.azure.com/{organization}/{project}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/test/runs?api-version=7.1` | List test runs |
| GET | `/test/runs/{runId}?api-version=7.1` | Get test run |
| GET | `/test/runs/{runId}/results?api-version=7.1` | List test results |
| GET | `/test/runs/{runId}/results/{testCaseResultId}?api-version=7.1` | Get test result |
| GET | `/test/runs/{runId}/statistics?api-version=7.1` | Get test run statistics |
| GET | `/test/runs/{runId}/attachments?api-version=7.1` | List test run attachments |
| GET | `/test/runs/{runId}/attachments/{attachmentId}?api-version=7.1` | Get test run attachment |
| GET | `/test/runs/{runId}/results/{testCaseResultId}/attachments?api-version=7.1` | List test result attachments |
| GET | `/test/runs/{runId}/results/{testCaseResultId}/attachments/{attachmentId}?api-version=7.1` | Get test result attachment |
| GET | `/test/plans?api-version=7.1` | List test plans |
| GET | `/test/plans/{planId}?api-version=7.1` | Get test plan |
| GET | `/test/plans/{planId}/suites?api-version=7.1` | List test suites |
| GET | `/test/plans/{planId}/suites/{suiteId}?api-version=7.1` | Get test suite |
| GET | `/test/plans/{planId}/suites/{suiteId}/points?api-version=7.1` | List test points |
| GET | `/test/plans/{planId}/suites/{suiteId}/points/{pointId}?api-version=7.1` | Get test point |
| GET | `/test/plans/{planId}/suites/{suiteId}/testcases?api-version=7.1` | List suite test cases |
| GET | `/test/plans/{planId}/suites/{suiteId}/testcases/{testCaseId}?api-version=7.1` | Get suite test case |
| GET | `/test/plans/{planId}/variables?api-version=7.1` | List test variables |
| GET | `/test/plans/{planId}/variables/{testVariableId}?api-version=7.1` | Get test variable |
| GET | `/test/plans/{planId}/configurations?api-version=7.1` | List test configurations |
| GET | `/test/plans/{planId}/configurations/{testConfigId}?api-version=7.1` | Get test configuration |
| GET | `/test/result/{testCaseResultId}?api-version=7.1` | Get test result by ID |
| GET | `/test/iterations/{iterationId}?api-version=7.1` | Get test iteration |
| GET | `/test/suites/{suiteId}/testcases/{testCaseId}?api-version=7.1` | Get test case in suite |
| GET | `/test/codes?api-version=7.1` | List test codes |
| GET | `/test/settings?api-version=7.1` | Get test settings |
| GET | `/test/session?api-version=7.1` | Get test session |
| GET | `/test/message/{messageId}?api-version=7.1` | Get test message |
| GET | `/test/actionresults/{actionResultId}?api-version=7.1` | Get test action result |
| GET | `/test/resultdetails/{testRunId}?api-version=7.1` | Get test result details |
| GET | `/test/runcreatelist?api-version=7.1` | Get test run create list |
| GET | `/test/testfailuretype?api-version=7.1` | List test failure types |
| GET | `/test/testresulthistory?api-version=7.1` | Get test result history |
| GET | `/test/testsettings/{testSettingsId}?api-version=7.1` | Get test settings by ID |
| GET | `/test/suite/{suiteId}?api-version=7.1` | Get test suite by ID |
| GET | `/test/suiteentry/{suiteEntryId}?api-version=7.1` | Get suite entry |

---

## 11. Artifacts (Feeds)

Base: `https://feeds.dev.azure.com/{organization}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/packaging/feeds?api-version=7.1` | List feeds |
| GET | `/packaging/feeds/{feedId}?api-version=7.1` | Get feed |
| GET | `/packaging/feeds/{feedId}/packages?api-version=7.1` | List packages |
| GET | `/packaging/feeds/{feedId}/packages/{packageId}?api-version=7.1` | Get package |
| GET | `/packaging/feeds/{feedId}/packages/{packageId}/versions?api-version=7.1` | List package versions |
| GET | `/packaging/feeds/{feedId}/packages/{packageId}/versions/{packageVersionId}?api-version=7.1` | Get package version |
| GET | `/packaging/feeds/{feedId}/packages/{packageId}/versions/{packageVersionId}/download?api-version=7.1` | Download package version |
| GET | `/packaging/feeds/{feedId}/retentionpolicies?api-version=7.1` | Get feed retention policy |
| GET | `/packaging/feeds/{feedId}/permissions?api-version=7.1` | List feed permissions |
| GET | `/packaging/feeds/{feedId}/views?api-version=7.1` | List feed views |
| GET | `/packaging/feeds/{feedId}/views/{viewId}?api-version=7.1` | Get feed view |
| GET | `/packaging/feeds/{feedId}/upstreams?api-version=7.1` | List upstream sources |
| GET | `/packaging/feeds/{feedId}/upstreams/{upstreamId}?api-version=7.1` | Get upstream source |
| GET | `/packaging/packagesbatch?api-version=7.1` | Get packages batch |

---

## 12. Wikis

Base: `https://dev.azure.com/{organization}/{project}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/wiki/wikis?api-version=7.1` | List wikis |
| GET | `/wiki/wikis/{wikiIdentifier}?api-version=7.1` | Get wiki |
| GET | `/wiki/wikis/{wikiIdentifier}/pages?api-version=7.1` | List wiki pages |
| GET | `/wiki/wikis/{wikiIdentifier}/pages/{pagePath}?api-version=7.1` | Get wiki page |
| GET | `/wiki/wikis/{wikiIdentifier}/search?api-version=7.1` | Search wiki |
| GET | `/wiki/wikis/{wikiIdentifier}/pagesattachment/{attachmentName}?api-version=7.1` | Get wiki attachment |
| GET | `/wiki/wikis/{wikiIdentifier}/pagesbatch?api-version=7.1` | Get wiki pages batch |

---

## 13. Security

Base: `https://dev.azure.com/{organization}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/securitynamespaces/{securityNamespaceId}?api-version=7.1` | Get security namespace |
| GET | `/securitynamespaces?api-version=7.1` | List security namespaces |
| GET | `/accesscontrollists/{securityNamespaceId}?api-version=7.1` | Get access control lists |
| GET | `/accesscontrollists/{securityNamespaceId}/{permissions}?api-version=7.1` | Get ACL by permissions |
| GET | `/permissions/{securityNamespaceId}/{permissions}?api-version=7.1` | Get permissions |
| GET | `/permissionsevaluation?api-version=7.1` | Evaluate permissions |

---

## 14. Notification (Notifications)

Base: `https://dev.azure.com/{organization}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/notification/subscriptions?api-version=7.1` | List subscriptions |
| GET | `/notification/subscriptions/{subscriptionId}?api-version=7.1` | Get subscription |
| GET | `/notification/subscriptions/{subscriptionId}/userSettings?api-version=7.1` | Get subscription user settings |
| GET | `/notification/eventtypes?api-version=7.1` | List event types |
| GET | `/notification/eventtypes/{eventType}?api-version=7.1` | Get event type |
| GET | `/notification/events/{eventId}?api-version=7.1` | Get event |
| GET | `/notification/events?api-version=7.1` | List events |
| GET | `/notification/stats?api-version=7.1` | Get notification stats |
| GET | `/notification/batchedresults/{batchId}?api-version=7.1` | Get batched notification results |

---

## 15. Service Endpoints (Service Connections)

Base: `https://dev.azure.com/{organization}/{project}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/serviceendpoint/endpoints?api-version=7.1` | List service endpoints |
| GET | `/serviceendpoint/endpoints/{endpointId}?api-version=7.1` | Get service endpoint |
| GET | `/serviceendpoint/endpoints/{endpointId}/executionhistory?api-version=7.1` | Get endpoint execution history |
| GET | `/serviceendpoint/types?api-version=7.1` | List service endpoint types |
| GET | `/serviceendpoint/endpointproxy?api-version=7.1` | Get endpoint proxy |
| GET | `/serviceendpoint/endpointproxy/{endpointId}?api-version=7.1` | Get endpoint proxy by ID |

---

## 16. Hooks (Service Hooks)

Base: `https://dev.azure.com/{organization}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/hooks/consumers?api-version=7.1` | List consumers |
| GET | `/hooks/consumers/{consumerId}?api-version=7.1` | Get consumer |
| GET | `/hooks/consumers/{consumerId}/action?api-version=7.1` | List consumer actions |
| GET | `/hooks/publishers?api-version=7.1` | List publishers |
| GET | `/hooks/publishers/{publisherId}?api-version=7.1` | Get publisher |
| GET | `/hooks/publishers/{publisherId}/eventtypes?api-version=7.1` | List publisher event types |
| GET | `/hooks/publishers/{publisherId}/eventtypes/{eventTypeId}?api-version=7.1` | Get publisher event type |
| GET | `/hooks/publishers/{publisherId}/eventtypes/{eventTypeId}/inputvalues?api-version=7.1` | Get event type input values |
| GET | `/hooks/subscriptions?api-version=7.1` | List subscriptions |
| GET | `/hooks/subscriptions/{subscriptionId}?api-version=7.1` | Get subscription |
| GET | `/hooks/testrequests?api-version=7.1` | List test requests |

---

## 17. Extensions (Extension Management)

Base: `https://extmgmt.dev.azure.com/{organization}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/extensionmanagement/installedextensions?api-version=7.1` | List installed extensions |
| GET | `/extensionmanagement/installedextensions/{publisherName}/{extensionName}?api-version=7.1` | Get installed extension |
| GET | `/extensionmanagement/installedextensionsbyname/{publisherName}/{extensionName}?api-version=7.1` | Get extension by name |

---

## 18. Audit

Base: `https://auditservice.dev.azure.com/{organization}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/audit/auditlog?api-version=7.1-preview.1` | Get audit log |
| GET | `/audit/auditlog/download?api-version=7.1-preview.1` | Download audit log |
| GET | `/audit/streams?api-version=7.1-preview.1` | List audit streams |
| GET | `/audit/streams/{streamId}?api-version=7.1-preview.1` | Get audit stream |
| GET | `/audit/logtypes?api-version=7.1-preview.1` | List audit log types |

---

## 19. Profile

Base: `https://app.vssps.visualstudio.com/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/profile/profiles/{profileId}?api-version=7.1` | Get profile |
| GET | `/profile/profiles/me?api-version=7.1` | Get my profile |
| GET | `/profile/avatars/{profileId}?api-version=7.1` | Get avatar |
| GET | `/profile/regions?api-version=7.1` | List regions |
| GET | `/profile/timezones?api-version=7.1` | List time zones |

---

## 20. Policies (Code Policy)

Base: `https://dev.azure.com/{organization}/{project}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/policy/configurations?api-version=7.1` | List policy configurations |
| GET | `/policy/configurations/{configurationId}?api-version=7.1` | Get policy configuration |
| GET | `/policy/configurations/{configurationId}/revisions?api-version=7.1` | List policy configuration revisions |
| GET | `/policy/configurations/{configurationId}/revisions/{revisionId}?api-version=7.1` | Get policy revision |
| GET | `/policy/types?api-version=7.1` | List policy types |
| GET | `/policy/types/{typeId}?api-version=7.1` | Get policy type |
| GET | `/policy/evaluations/{configurationId}?api-version=7.1` | List policy evaluations |
| GET | `/policy/evaluations/{configurationId}/{evaluationId}?api-version=7.1` | Get policy evaluation |

---

## 21. Operations

Base: `https://dev.azure.com/{organization}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/operations/{operationId}?api-version=7.1` | Get operation status |

---

## 22. Accounts

Base: `https://app.vssps.visualstudio.com/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/accounts?api-version=7.1` | List accounts (organizations) for a member |

---

## 23. Symbol (Symbol Server)

Base: `https://artifacts.dev.azure.com/{organization}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/symbol/requests/{requestId}?api-version=7.1` | Get symbol request |
| GET | `/symbol/requests?api-version=7.1` | List symbol requests |

---

## 24. NuGet / Maven / npm / PyPI / Universal (under Packaging)

Base: `https://feeds.dev.azure.com/{organization}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/packaging/feeds/{feedId}/nuget/packages/{packageId}?api-version=7.1` | Get NuGet package |
| GET | `/packaging/feeds/{feedId}/nuget/packages?api-version=7.1` | List NuGet packages |
| GET | `/packaging/feeds/{feedId}/npm/packages/{packageId}?api-version=7.1` | Get npm package |
| GET | `/packaging/feeds/{feedId}/npm/packages?api-version=7.1` | List npm packages |
| GET | `/packaging/feeds/{feedId}/maven/packages/{groupId}/{artifactId}?api-version=7.1` | Get Maven package |
| GET | `/packaging/feeds/{feedId}/maven/packages?api-version=7.1` | List Maven packages |
| GET | `/packaging/feeds/{feedId}/pypi/packages/{packageId}?api-version=7.1` | Get PyPI package |
| GET | `/packaging/feeds/{feedId}/pypi/packages?api-version=7.1` | List PyPI packages |
| GET | `/packaging/feeds/{feedId}/universal/packages/{packageId}?api-version=7.1` | Get Universal package |
| GET | `/packaging/feeds/{feedId}/universal/packages?api-version=7.1` | List Universal packages |

---

## 25. Boards

Base: `https://dev.azure.com/{organization}/{project}/_apis`

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/boards/boards?api-version=7.1` | List boards |
| GET | `/boards/boards/{boardId}?api-version=7.1` | Get board |
| GET | `/boards/boards/{boardId}/columns?api-version=7.1` | Get board columns |
| GET | `/boards/boards/{boardId}/rows?api-version=7.1` | Get board rows |

---

## Summary

| Category | Approx. GET Endpoints |
|----------|----------------------|
| Member Entitlement (Users) | 4 |
| Graph (Users/Groups) | 10 |
| Core (Projects/Teams) | 8 |
| Agent Pools & Agents | 11 |
| Pipelines (YAML) | 6 |
| Builds | 19 |
| Releases | 18 |
| Git (Repos) | 34 |
| Work Item Tracking | 32 |
| Test | 41 |
| Artifacts (Feeds) | 14 |
| Wikis | 7 |
| Security | 5 |
| Notification | 9 |
| Service Endpoints | 5 |
| Hooks | 10 |
| Extensions | 3 |
| Audit | 5 |
| Profile | 4 |
| Policies | 8 |
| Operations | 1 |
| Accounts | 1 |
| Symbol | 2 |
| Packaging (NuGet/Maven/npm/PyPI/Universal) | 10 |
| Boards | 4 |
| **Total** | **~271 GET endpoints** |
