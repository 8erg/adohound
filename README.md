# azdohound
OpenGraph collector for Azure DevOps

## Todo

+ [x] Getting familiar with Azure DevOps
+ [x] Identifying main components
+ [x] Identifying Nodes & Edges
+ [x] Sorting API request
+ [x] Implementing authentication
+ [x] Implementing models
+ [x] Implementing source
+ [x] First Test Run
    + [x] Collect
    + [x] Preprocess
    + [x] Convert
+ [x] First Load in BloodHound
+ [x] Fixing relationships + Testing 
+ [ ] Finishing First Version of the collector
    + [x] Implement permission/edges with users/groups/project
    + [x] check out pipelines fetching
    + [x] Implement icon upload
    + [x] Implemant Team/users member_of edge
    + [x] Implement team/project permissions edges
    + [x] Separte group, groupRule and Team
    + [x] Implement permissions user on group & group on group
    + [x] Implement permissions user/group on pipeline
    + [ ] Implement permission/edges at org level
    + [ ] Fix pipeline contains relation with project
    + [ ] Fix node id, for consistency
    + [ ] Implement Hybrid edges with entra id and users/group
    + [ ] create a script that clears everything (output, graph, lookup.db)
    + [ ] Add service principals fetch


## Refactoring

+ Fetch identities and link it to object (users,groups,teams,groupRule)
















