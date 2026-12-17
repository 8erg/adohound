# Schema

## Nodes

Nodes correspond to each object type.

| Node | Description | Icon | Color |
|---|---|---|---|
| ADO_ORG | Azure DevOps organization | building | #1565C0 |
| ADO_PROJECT | Logical container for repos, pipelines, boards, and artifacts | folder | #00897B |
| ADO_USER | Individual Azure DevOps user identity | user | #2E7D32 |
| ADO_GROUP | Collection of users and nested groups with shared permissions | users | #E65100 |
| ADO_TEAM | Subset of users within a project | users | #BF360C |
| ADO_SERVICE_PRINCIPAL | Application/service identity with its own permissions | key | #1B5E20 |
| ADO_PIPELINE | Build or release pipeline definition | bolt | #F9A825 |
| ADO_REPO | Git repository | code | #00838F |
| ADO_BRANCH | Git branch within a repository | code-branch | #0097A7 |
| ADO_BRANCH_POLICY | Branch protection policy (required reviewers, build validation, etc.) | shield | #00ACC1 |
| ADO_VARIABLEGROUP | Collection of variables and secrets consumed by pipelines | box-archive | #4E342E |
| ADO_SERVICE_CONNECTION | Connection to external services (Azure, GitHub, etc.) | link | #0277BD |
| ADO_AGENTPOOL | Pool of build/deployment agents | hard-drive | #455A64 |
| ADO_AGENT_QUEUE | Project-scoped proxy for an agent pool | layer-group | #607D8B |
| ADO_AGENT | Individual pipeline agent machine | terminal | #37474F |
| ADO_FEED | Azure Artifacts package feed | rss | #673AB7 |
| ADO_ARTIFACT | Package artifact (NuGet, npm, Maven, etc.) | box-open | #D84315 |
| ADO_EXTENSION | Marketplace extension installed on the organization | puzzle | #6A1B9A |
| ADO_ENV | Pipeline environment (approvals, checks, resources) | server | #546E7A |
| ADO_DEPLOYMENTPOOL | Deployment pool for release pipelines | server | #546E7A |
| ADO_SERVICE_HOOKS | Service hook subscription | webhook | #283593 |

---

## Edges

All edges are prefixed by `ADO_` to make them distinct from other collectors' edges.

### Azure DevOps Edges

ADO edges create relations between Azure DevOps nodes.

#### Structural & Containment

| Edge Type | Source | Target |
|---|---|---|
| `ADO_Contains` | ADO_ORG | ADO_USER |
| `ADO_Contains` | ADO_ORG | ADO_GROUP |
| `ADO_Contains` | ADO_ORG | ADO_SERVICE_PRINCIPAL |
| `ADO_Contains` | ADO_ORG | ADO_PROJECT |
| `ADO_Contains` | ADO_ORG | ADO_AGENTPOOL |
| `ADO_Contains` | ADO_ORG | ADO_FEED |
| `ADO_Contains` | ADO_PROJECT | ADO_PIPELINE |
| `ADO_Contains` | ADO_PROJECT | ADO_REPO |
| `ADO_Contains` | ADO_PROJECT | ADO_VARIABLEGROUP |
| `ADO_Contains` | ADO_PROJECT | ADO_SERVICE_CONNECTION |
| `ADO_Contains` | ADO_PROJECT | ADO_FEED |
| `ADO_Contains` | ADO_AGENTPOOL | ADO_AGENT |
| `ADO_Contains` | ADO_FEED | ADO_ARTIFACT |
| `ADO_BelongsTo` | ADO_GROUP | ADO_PROJECT |
| `ADO_Has_Branch` | ADO_REPO | ADO_BRANCH |
| `ADO_Has_Branch_Policy` | ADO_BRANCH | ADO_BRANCH_POLICY |
| `ADO_Has_Feed_Upstream_Source` | ADO_FEED | ADO_FEED |

#### Membership

| Edge Type | Source | Target |
|---|---|---|
| `ADO_MemberOf` | ADO_USER | ADO_GROUP |
| `ADO_MemberOf` | ADO_GROUP | ADO_GROUP |
| `ADO_MemberOf` | ADO_SERVICE_PRINCIPAL | ADO_GROUP |

#### Usage & Execution

| Edge Type | Source | Target |
|---|---|---|
| `ADO_CanUse` | ADO_PROJECT | ADO_AGENTPOOL |
| `ADO_CanUse` | ADO_PROJECT | ADO_AGENT_QUEUE |
| `ADO_CanUse` | ADO_PIPELINE | ADO_VARIABLEGROUP |
| `ADO_CanUse` | ADO_PIPELINE | ADO_SERVICE_CONNECTION |
| `ADO_CanUse` | ADO_PIPELINE | ADO_AGENT_QUEUE |
| `ADO_Runs_With_Repo` | ADO_PIPELINE | ADO_REPO |
| `ADO_Runs_In_Pool` | ADO_PIPELINE | ADO_AGENTPOOL |
| `ADO_Triggered_By_Branch` | ADO_PIPELINE | ADO_BRANCH |
| `ADO_Represents_At_Project_Level` | ADO_AGENT_QUEUE | ADO_AGENTPOOL |

#### Project-Level Permissions

| Edge Type | Source | Target |
|---|---|---|
| `ADO_Can_Update_Visibility` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_PROJECT |
| `ADO_Can_Manage_Prop` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_PROJECT |
| `ADO_Can_Edit_Info` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_PROJECT |
| `ADO_Can_Administer_Build` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_PROJECT |
| `ADO_Can_Start_Build` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_PROJECT |
| `ADO_Can_Create_Build_Pipeline` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_PROJECT |
| `ADO_Can_Create_Library_Item` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_PROJECT |
| `ADO_Can_Create_Service_Connection` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_PROJECT |

#### Organization-Level Permissions

| Edge Type | Source | Target |
|---|---|---|
| `ADO_Can_View_Collection_Info` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_ORG |
| `ADO_Can_Edit_Collection_Info` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_ORG |
| `ADO_Can_Create_Projects` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_ORG |
| `ADO_Can_Alter_Trace` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_ORG |
| `ADO_Can_Manage_Enterprise_Policies` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_ORG |
| `ADO_Can_Manage_Process_Template` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_ORG |

#### Group-Level Permissions

| Edge Type | Source | Target |
|---|---|---|
| `ADO_Can_View_Identity_Info` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_GROUP |
| `ADO_Can_Edit_Identity_Info` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_GROUP |
| `ADO_Can_Manage_Group_Membership` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_GROUP |
| `ADO_Can_Create_Identity_Scopes` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_GROUP |

#### Pipeline-Level Permissions

| Edge Type | Source | Target |
|---|---|---|
| `ADO_Can_Edit_Definition` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_PIPELINE |
| `ADO_Can_Administer_Permissions` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_PIPELINE |
| `ADO_Can_Queue` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_PIPELINE |
| `ADO_Can_Bypass_Build_Policy` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_PIPELINE |

#### Variable Group Permissions

| Edge Type | Source | Target |
|---|---|---|
| `ADO_Can_View_Library_Item` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_VARIABLEGROUP |
| `ADO_Can_View_Library_Item_Secrets` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_VARIABLEGROUP |
| `ADO_Can_Use_Library_Item` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_VARIABLEGROUP |
| `ADO_Can_Administer_Library_Item` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_VARIABLEGROUP |
| `ADO_Owns_Library_Item` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_VARIABLEGROUP |

#### Repository Permissions

| Edge Type | Source | Target |
|---|---|---|
| `ADO_Can_Read_Repo` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_REPO |
| `ADO_Can_Contribute` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_REPO |
| `ADO_Can_Create_Branch` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_REPO |
| `ADO_Can_Edit_Branch_Policies` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_REPO |
| `ADO_Can_Remove_Others_Locks` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_REPO |
| `ADO_Can_Manage_Branch_Permissions` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_REPO |
| `ADO_Can_Contribute_To_Pull_Request` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_REPO |
| `ADO_Can_Manage_Branch_Settings` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_REPO |

#### Service Connection Permissions

| Edge Type | Source | Target |
|---|---|---|
| `ADO_Can_Use_Service_Connection` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_SERVICE_CONNECTION |
| `ADO_Can_Administer_Service_Connection` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_SERVICE_CONNECTION |
| `ADO_Can_View_Service_Connection` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_SERVICE_CONNECTION |

#### Agent Pool & Queue Permissions

| Edge Type | Source | Target |
|---|---|---|
| `ADO_Can_View` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_AGENTPOOL / ADO_AGENT_QUEUE |
| `ADO_Can_Manage` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_AGENTPOOL / ADO_AGENT_QUEUE |
| `ADO_Can_Administer` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_AGENTPOOL / ADO_AGENT_QUEUE |

#### Feed Permissions

| Edge Type | Source | Target |
|---|---|---|
| `ADO_Can_Read` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_FEED |
| `ADO_Can_Contribute` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_FEED |
| `ADO_Can_Collaborate` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_FEED |
| `ADO_Can_Administer` | ADO_USER / ADO_GROUP / ADO_SERVICE_PRINCIPAL | ADO_FEED |

---

### Hybrid Edges

Hybrid edges establish connections between Azure DevOps and other technologies.

| Edge Type | Source Graph | Target Graph | Source Node | Target Node |
|---|---|---|---|---|
| `ADO_LinkedTo` | ADO | Azure | ADO_USER | AZUser |
| `ADO_LinkedTo` | ADO | Azure | ADO_GROUP | AZGroup |
| `ADO_LinkedTo` | ADO | Azure | ADO_SERVICE_PRINCIPAL | AZServicePrincipal |
| `ADO_LinkedTo` | ADO | Azure | ADO_SERVICE_CONNECTION | AZApp |

The following collectors must be used in order to use those hybrid graphs:

- [AzureHound](https://support.bloodhoundenterprise.io/hc/en-us/articles/17361163383195-Azure-OpenSource-Collectors) for Azure (Entra ID)

The output results of these collectors must be uploaded on BloodHound **before** the Azure DevOps output is uploaded. BloodHound will then automatically establish the connection between the graphs.

#### ADO_LinkedTo

The `ADO_LinkedTo` edge allows you to connect Azure DevOps and Azure graphs. It creates a bidirectional link:

- `ADO_USER` <-> `AZUser` for AAD-backed users (security descriptor starts with `aad`)
- `ADO_GROUP` <-> `AZGroup` for AAD-backed groups (security descriptor starts with `aadgp`)
- `ADO_SERVICE_PRINCIPAL` <-> `AZServicePrincipal` for AAD-backed service principals
- `ADO_SERVICE_CONNECTION` -> `AZApp` when a service connection is backed by an Azure App registration

The link is established based on stable identifiers:

- Users are matched by **user principal name** (`userprincipalname`)
- Groups are matched by **display name**
- Service principals are matched by **service principal name**
- Service Connections are matched by **Azure service principal ID**

> Since links are identifier-based, there is a minimal risk of collision. Ensure that the Azure collector is run first so that the Azure nodes exist before the Azure DevOps graph is uploaded.