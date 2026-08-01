import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from dlt.sources.rest_api import RESTClient

from debugging import info_json,info
from manage_namespaces import get_security_namespace
from util import generate_node_id, decode_permissions
from continuation_token_paginator import ContinuationTokenPaginator


def fetch_repos(ctx):
    nbr_repos = 0
    paginator = ContinuationTokenPaginator()
    
    for project in ctx.projects:
        try:
            repos = ctx.client.get(f"/{ctx.org_name}/{project.get("id")}/_apis/git/repositories").json().get("value",[])
            
            for repo in repos:
                repo["node_id"] = generate_node_id(repo.get("id"),ctx.org_name + "REPO")
                repo["org_name"] = ctx.org_name
                nbr_repos += 1

                ctx.repos.append(repo)
            
        except Exception as e:
            if e.response is not None:
                status = e.response.status_code if hasattr(e, 'response') else 'N/A'
                info(f"fetch_repos {ctx.org_name}/{project.get("id")}: HTTP {status}")
            info(e)
    
    return {"nbr_repos" : nbr_repos}


