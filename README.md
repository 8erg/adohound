# azdohound
OpenGraph collector for Azure DevOps

## Todo

+ [ x ] Getting familiar with Azure DevOps
+ [ x ] Identifying main components
+ [ ] Identifying Nodes & Edges
    + [ ] Relation between users & Groups
+ [ ] Sorting API request
+ [ ] Implementing authentication
+ [ ] Implementing models
+ [ ] Implementing source
+ [ ] First Test Run




## Nodes

**Relation User, Group, Org


### Organization Level 

+ AZDO_Organization
    - `HAS_PROJECT`
    - `HAS_USER`
    - `HAS_OWNER`
    - `HAS_GROUP`
    - `HAS_EXTENSION`
    - `HAS_POLICY`
    - `HAS_AGENT_POOL`
    - `HAS_DEPLOYMENT_POOL`
    - `HAS_OAUTH`
    - `HAS_REPO`
    - `HAS_ARTIFACT`
    - `HAS_EXTERNAL_IDENTITY`
+ AZDO_Project
    + `OWNED_BY`
+ AZDO_User
    - `IS_OWNER_OF_ORG`
    - `CAN_ADD_USER_TO_PROJECT`
    - `MEMBER_OF_ORG`
    - `MEMBER_OF_GROUP`
    - `CAN_ACCESS_*`
    - `CAN_MANAGE_AGENT_POOL_*`
    - `CAN_MANAGE_DEPLOYMENT_POOL`
    - `CAN_INVITE_USER_TO_ORG`
    - `CAN_ADD_USER_TO_ORG`
    - `CAN_MANAGE_PROJECT`
+ AZDO_GroupRule
    + `HAS_MEMBER`
    + `HAS_ROLE_ON_PROJECT`
+ AZDO_OrgGroup
+ AZDO_Extension
    + `INSTALLED_ON`
+ AZDO_OrganizationPolicy
    + `OWNED_BY`
+ AZDO_AgentPool
    - `HAS_AGENT`
+ AZDO_AGENT
    - `IS_PART_OF`
    - `MANAGED_BY`
+ AZDO_DeploymentPool
    - `DEPLOYED_FOR_PROJECT`
    - `MANAGED_BY`
    - `HAS_TARGET`
+ AZDO_TARGET
+ AZDO_Repository
+ AZDO_Artifact
+ AZDO_ExternalIdentity
+ AZDO_Service Principal
+ AZDO_PERSONAL_ACCESS_TOKEN

### Project Level

+ AZDO_Team
+ AZDO_Group
+ AZDO_ServiceHook
+ AZDO_Boards
    + AZDO_WorkItem
+ AZDO_Pipeline (some edges can only be enforced at the organization level)
    + AZDO_Environment
    + AZDO_VariableGroup
+ AZDO_ServiceConnection
+ AZDO_XAMLBuildService
+ AZDO_Repository
    + AZDO_Branch
+ AZDO_Artifact
    + AZDO_Feed


### Question

+ Vu que les identités proviennet d'Entra ID, il faudrait que j'inclus (service principal et toute la patente?)

+ Les agent pool/deployment tool roule des commandes sur des serveurs/vm/ comment appeler les nodes, les regrouper sur un meme node ou les differencier

+ Pour les groupes, il y'en a au niveau de l'organization, mais aussi au niveau du projet, est-ce que, selon toi, ça serait mieux de créer de node différent ou bien un edge liant soit à une org/project

+ J'ai de la misère pour faire les edges pour les permissions, est-ce que je dois les faire granulairement (genre has_administer_process[Board], can_make_requests_on_behalf_of_others[Service Account], etc...) ou bien en rajoutant le edge has_permission et liant au node aproprier suffit









