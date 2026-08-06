from debugging import info_json,info
from manage_namespaces import get_security_namespace
from util import generate_node_id, decode_permissions


def fetch_repos(ctx):
    nbr_repos = 0
    
    for project in ctx.projects:
        try:
            repos = ctx.client.get(f"/{ctx.org_name}/{project.get("id")}/_apis/git/repositories").json().get("value",[])
            
            for repo in repos:
                repo["node_id"] = generate_node_id(repo.get("id"),ctx.org_name + "REPO")
                repo["org_name"] = ctx.org_name
                repo["is_deleted"] = "no"
                repo["project_id"] = project.get("id")
                nbr_repos += 1

                ctx.repos.append(repo)
        except Exception as e:
            if e.response is not None:
                status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                info(f"fetch_repos {ctx.org_name}/{project.get("id")}: HTTP {status}")
            info(e)
    
    return {"nbr_repos" : nbr_repos}

def fetch_deleted_repos(ctx):
    nbr_repos = 0
    
    for project in ctx.projects:
        try:
            repos = ctx.client.get(f"/{ctx.org_name}/{project.get("id")}/_apis/git/deletedrepositories").json().get("value",[])
            
            for repo in repos:
                repo["node_id"] = generate_node_id(repo.get("id"),ctx.org_name + "REPO")
                repo["org_name"] = ctx.org_name
                repo["is_deleted"] = "yes"
                repo["project_id"] = project.get("id")
                nbr_repos += 1

                ctx.repos.append(repo)            
        except Exception as e:
            if e.response is not None:
                status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                info(f"fetch_deleted_repos {ctx.org_name}/{project.get("id")}: HTTP {status}")
            info(e)
    
    return {"nbr_repos_deleted" : nbr_repos}


def fetch_repo_branches(ctx):
    nbr_branches = 0
    
    for repo in ctx.repos:
        try:
            branches = ctx.client.get(f"/{ctx.org_name}/{repo.get("project_id")}/_apis/git/repositories/{repo.get("id")}/refs").json().get("value",[])
            
            for branch in branches:
                
                branch["node_id"] = generate_node_id(branch.get("objectId"),ctx.org_name + "BRANCH")
                branch["org_name"] = ctx.org_name
                branch["repo_id"] = repo.get("id")
                nbr_branches += 1

                ctx.branches.append(branch)

        except Exception as e:
            if e.response is not None:
                status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                info(f"fetch_repo_branches {ctx.org_name}/{repo.get("id")}: HTTP {status}")
            info(e)
    
    return {"nbr_branches" : nbr_branches}



def convert_permissions(ctx, acl: dict, ns: dict, repo_id: str):
    for descriptor, ace in acl.get("acesDictionary", {}).items():
        effective_allows = decode_permissions(ace.get("extendedInfo", {}).get("effectiveAllow", 0), ns["actions"])
        ctx.repo_permissions.setdefault(descriptor,{})[repo_id] = {
            "effective_allows": effective_allows
        }
        info_json(ctx.repo_permissions)


def fetch_repo_permissions(ctx):
    nbr_perm = 0
    ns = get_security_namespace(ctx,"Git Repositories")

    for repo in ctx.repos:
        try:
            acls = ctx.client.get(
                f"{ctx.org_name}/_apis/accesscontrollists/{ns.get("namespaceId")}"
                f"?token=repoV2/{repo.get("project_id")}/{repo.get("id")}"
                f"&includeExtendedInfo=true").json().get("value",[])

            for acl in acls:
                convert_permissions(ctx, acl,ns, repo["node_id"])
                nbr_perm += 1
        except Exception as e:
            if e.response is not None:
                status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                info(f"fetch_pipeline_permissions {ctx.org_name}/{repo.get("name")}: HTTP {status}")
            info(e)

    return {"nbr_repo_permissions" : nbr_perm}

