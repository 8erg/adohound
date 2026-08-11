import json
from debugging import info_json,info,warn
from manage_namespaces import get_security_namespace
from util import generate_node_id, decode_permissions


def fetch_branches(ctx):
    nbr_branches = 0
    
    for repo in ctx.repos:
        try:
            branches = ctx.client.get(f"/{ctx.org_name}/{repo.get("project_id")}/_apis/git/repositories/{repo.get("id")}/refs").json().get("value",[])
            
            for branch in branches:
                
                branch["node_id"] = generate_node_id(branch.get("objectId"),ctx.org_name + "BRANCH")
                branch["org_name"] = ctx.org_name
                branch["repo_id"] = repo.get("id")
                branch["project_id"] = repo.get("project_id")
                nbr_branches += 1

                ctx.branches.append(branch)

        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                warn(f"fetch_repo_branches {ctx.org_name}/{repo.get("id")}: HTTP {status}")
            warn(e)
    
    return {"nbr_branches" : nbr_branches}


def fetch_branch_policies(ctx):
    nbr_policies = 0

    for repo in ctx.repos:
        try:
            policies = ctx.client.get(f"/{ctx.org_name}/{repo.get("project_id")}/_apis/policy/configurations"
                                      f"?repositoryId={repo.get("id")}").json().get("value",[])
                                      #f"&refName={branch.get("name")}").json().get("value",[])

           # info(f"REPO_ID : {repo.get("id")}")
#
            #info(f"REPO_ID : {branch.get("repo_id")}, BRANCH_NAME : {branch.get("name")}")
            for policy in policies:
                settings = policy.get("settings")
                scope = settings.get("scope")[0]
                type = policy.get("type").get("displayName","None")
                refName = scope.get("refName") if not scope.get("refName") == None else "DefaultBranch"
                repo_id = scope.get("repositoryId","")

                branch_policy = {
                    "id" : generate_node_id(policy.get("id"),ctx.org_name + "POLICY"),
                    "ref_name" : refName,
                    "policy_type" : type,
                    "is_enabled" : str(policy.get("isEnabled")),
                    "is_blocking" :  str(policy.get("isBlocking")),
                    "is_deleted" :  str(policy.get("isDeleted")),
                    "is_enterprised_managed" : str(policy.get("isEnterpriseManaged")),
                    "project_id" : repo.get("project_id") if not repo_id else "",
                    "repo_id": repo_id if repo_id else "",
                    "reviewers_ids" : settings.get("requiredReviewerIds",[]) if type.lower() == "Required reviewers".lower() else []
                    #"settings" : str(json.dump(settings)
                }
               # info(settings)
                nbr_policies += 1
                ctx.branch_policies.append(branch_policy)

        except Exception as e:
            response = getattr(e, "response", None)
            if response is not None:
                status = response.status_code
                warn(f"fetch_repo_branches_policies {ctx.org_name}/{repo.get("id")}: HTTP {status}")
            warn(e)
    
    return {"nbr_branches_policies" : nbr_policies}



