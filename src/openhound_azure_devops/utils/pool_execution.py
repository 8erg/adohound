import os

from manage_users import *
from manage_groups import *
from manage_projects import *
from manage_namespaces import *
from manage_pipelines import *
from manage_group_rules import *
from manage_variable_groups import *
from manage_orgs import *
from manage_teams import *
from manage_agent_pools import *
from manage_service_connections import *
from debugging import *
from util import *


def run_fetch_with_pool(ctx, stats: dict):
    nbr_workers = min(32, os.cpu_count() + 4)
    
    warn(f"[+] Numbers of workers : {nbr_workers}\n")
    
    with spinner("[+] Fetching orgs...", BLUE):
        fetch_orgs(ctx)
    
    with spinner("[+] Fetching namespaces...", BLUE):
        stats["nbr_ns"] = fetch_security_namespaces(ctx)

    with ThreadPoolExecutor(max_workers=nbr_workers) as pool:
        futures = {}
        
        for org in ctx.orgs:
            ctx.org_name = org["AccountName"]

        # --------------------FETCHING TOP-LEVEL RESOURCES------------------------#

            with spinner("[+] Fetching users...", BLUE):
                futures["USERS_FUTURE"] = pool.submit(fetch_users, ctx)

            with spinner("[+] Fetching service principals...", BLUE):
                futures["SP_FUTURE"] = pool.submit(fetch_service_principals, ctx)

            with spinner("[+] Fetching groups...", BLUE):
                futures["GROUP_FUTURE"] = pool.submit(fetch_groups,ctx)

            with spinner("[+] Fetching projects...", BLUE):
                futures["PROJECT_FUTURE"] = pool.submit(fetch_projects,ctx)

        # ---------------------FETCHING DEPENDANT RESOURCES-----------------------#            
 
            with spinner("[+] Fetching pipelines...", BLUE):
                try:
                    stats.update(futures["PROJECT_FUTURE"].result())
                except ValueError as e:
                    info(f"Error getting projects count from future obj : {e}")
                futures["PIPELINES_FUTURE"] = pool.submit(fetch_pipelines, ctx)
           
            with spinner("[+] Fetching variable groups...", BLUE):
                futures["VG_FUTURE"] = pool.submit(fetch_variable_groups, ctx)

            with spinner("[+] Fetching service connections...", BLUE):
                futures["SC_FUTURE"] = pool.submit(fetch_service_connections, ctx)


        # ------------------- FETCHING PERMISSION---------------------------------#   
            
            with spinner("[+] Fetching org permissions...", BLUE):
                futures["ORG_PERM"] = pool.submit(fetch_org_permissions, ctx)
            
            with spinner("[+] Fetching project permissions...", BLUE):
                futures["PROJ_PERM_FUTURE"] = pool.submit(fetch_project_permissions, ctx)

            with spinner("[+] Fetching group permissions...", BLUE):
                try:
                    stats.update(futures["GROUP_FUTURE"].result())
                except ValueError as e:
                    info(f"Error getting group count from future obj : {e}")
                futures["GROUP_PERM_FUTURE"] = pool.submit(fetch_group_permissions, ctx)
            
            with spinner("[+] Fetching pipeline permissions...", BLUE):
                try:
                    stats.update(futures["PIPELINES_FUTURE"].result())
                except ValueError as e:
                    info(f"Error getting pipelines count from future obj : {e}")
                futures["PIPE_PERM_FUTURE"] = pool.submit(fetch_pipeline_permissions, ctx)
            
            with spinner("[+] Fetching variable group permissions...", BLUE):
                try:
                    stats.update(futures["VG_FUTURE"].result())
                except ValueError as e:
                    info(f"Error getting variable group count from future obj : {e}")
                futures["VG_PERM_FUTURE"] = pool.submit(fetch_vg_permissions, ctx)

        with spinner("\n[+] Finising the rest of the unfinished fetch from the thread pool execution",YELLOW):
            get_remaining_results(futures,stats)


def get_remaining_results(futures: dict, stats: dict):
    try:
        stats.update(futures["USERS_FUTURE"].result())
        stats.update(futures["SP_FUTURE"].result())
        stats.update(futures["SC_FUTURE"].result())
        stats.update(futures["ORG_PERM_FUTURE"].result())
        stats.update(futures["PROJ_PERM_FUTURE"].result())
        stats.update(futures["GROUP_PERM_FUTURE"].result())
        stats.update(futures["PIPE_PERM_FUTURE"].result())
        stats.update(futures["VG_PERM_FUTURE"].result())
    except Exception as e:
        info(e)
