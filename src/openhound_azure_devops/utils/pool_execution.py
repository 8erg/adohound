import os

from openhound_azure_devops.utils.manage_users import *
from manage_groups import *
from manage_projects import *
from manage_namespaces import *
from manage_pipelines import *
from manage_group_rules import *
from manage_variable_groups import *
from manage_orgs import *
from manage_teams import *
from manage_agent_pools import *
from manage_agent_queues import *
from manage_service_connections import *
from manage_branches import *
from manage_repos import *
from manage_feeds import *
from debugging import *
from util import *

STATS = {
    "nbr_ns" : 0,
    "nbr_orgs" : 0,
}

def run_fetch_with_pool(ctx):
    nbr_workers = min(32, os.cpu_count() + 4)
    
    warn(f"[!] Numbers of workers : {nbr_workers}")
    
    with spinner("[+] Fetching orgs...", BLUE):
        STATS.update(fetch_orgs(ctx))
    
    with spinner("[+] Fetching namespaces...", BLUE):
        STATS.update(fetch_security_namespaces(ctx))
    
    try:
        with ThreadPoolExecutor(max_workers=nbr_workers) as pool:
            futures = {}

            for org in ctx.orgs:
                ctx.org_name = org["AccountName"]

            # --------------------FETCHING TOP-LEVEL RESOURCES------------------------#

                with spinner("[+] Fetching users...", BLUE):
                    futures["USERS"] = pool.submit(fetch_users, ctx)

                with spinner("[+] Fetching service principals...", BLUE):
                    futures["SP"] = pool.submit(fetch_service_principals, ctx)

                with spinner("[+] Fetching groups...", BLUE):
                    futures["GROUP"] = pool.submit(fetch_groups,ctx)

                with spinner("[+] Fetching projects...", BLUE):
                    futures["PROJECT"] = pool.submit(fetch_projects,ctx)

                with spinner("[+] Fetching agent pools...", BLUE):
                    futures["AP"] = pool.submit(fetch_agent_pools,ctx)

            # ---------------------FETCHING DEPENDANT RESOURCES-----------------------#            
    
                with spinner("[+] Fetching pipelines...", BLUE):
                    try:
                        STATS.update(futures["PROJECT"].result())
                    except ValueError as e:
                        warn(f"Error getting projects count from future obj : {e}")
                    finally:
                        futures["PIPELINES"] = pool.submit(fetch_pipelines, ctx)

                with spinner("[+] Fetching repos...",BLUE):
                    futures["REPOS"] = pool.submit(fetch_repos,ctx)
                    futures["DEL_REPOS"] = pool.submit(fetch_deleted_repos,ctx)

                with spinner("[+] Fetching variable groups...", BLUE):
                    futures["VG"] = pool.submit(fetch_variable_groups, ctx)

                with spinner("[+] Fetching service connections...", BLUE):
                    futures["SC"] = pool.submit(fetch_service_connections, ctx)

                with spinner("[+] Fetching branches...",BLUE):
                    try:
                        STATS.update(futures["REPOS"].result())
                        STATS.update(futures["DEL_REPOS"].result())
                    except ValueError as e:
                        warn(f"Error getting repos count from future obj : {e}")
                    finally:
                        futures["BRANCH"] = pool.submit(fetch_branches,ctx)

                with spinner("[+] Fetching agent queues...",BLUE):
                    futures["AGENT_QUEUES"] = pool.submit(fetch_agent_queues,ctx)

                with spinner("[+] Fetching agents...",BLUE):
                    try:
                        STATS.update(futures["AP"].result())
                    except ValueError as e:
                        warn(f"Error getting agent pools count from future obj : {e}")
                    finally:
                        futures["AGENTS"] = pool.submit(fetch_agents,ctx)

                with spinner("[+] Fetching feeds...",BLUE):
                    futures["FEEDS"] = pool.submit(fetch_feeds, ctx)

                with spinner("[+] Fetching artifacts of feeds...", BLUE):
                    try:
                        STATS.update(futures["FEEDS"].result())
                    except ValueError as e:
                        warn(f"Error getting feeds count from future obj : {e}")
                    finally:
                        futures["ARTIFACTS"] = pool.submit(fetch_feeds_artifacts, ctx)


            # ------------------- FETCHING PERMISSION---------------------------------#   

                with spinner("[+] Fetching org permissions...", BLUE):
                    futures["ORG_PERM"] = pool.submit(fetch_org_permissions, ctx)

                with spinner("[+] Fetching project permissions...", BLUE):
                    futures["PROJ_PERM"] = pool.submit(fetch_project_permissions, ctx)

                with spinner("[+] Fetching group permissions...", BLUE):
                    warn(f"Not fetching right now...:/")
                    
                    #try:
                    #    STATS.update(futures["GROUP"].result())
                    #except ValueError as e:
                    #    warn(f"Error getting group count from future obj : {e}")
                    #futures["GROUP_PERM"] = pool.submit(fetch_group_permissions, ctx)

                with spinner("[+] Fetching pipeline permissions...", BLUE):
                    try:
                        STATS.update(futures["PIPELINES"].result())
                    except ValueError as e:
                        warn(f"Error getting pipelines count from future obj : {e}")
                    finally:
                        futures["PIPE_PERM"] = pool.submit(fetch_pipeline_permissions, ctx)

                with spinner("[+] Fetching variable group permissions...", BLUE):
                    try:
                        STATS.update(futures["VG"].result())
                    except ValueError as e:
                        warn(f"Error getting variable group count from future obj : {e}")
                    finally:
                        futures["VG_PERM"] = pool.submit(fetch_vg_permissions, ctx)

                with spinner("[+] Fetching service connections permissions...", BLUE):
                    try:
                        STATS.update(futures["SC"].result())
                    except ValueError as e:
                        warn(f"Error getting variable group count from future obj : {e}")
                    finally:
                        futures["SC_PERM"] = pool.submit(fetch_sc_permissions,ctx)

                with spinner("[+] Fetching repos permissions...", BLUE):
                    futures["REPOS_PERM"] = pool.submit(fetch_repo_permissions,ctx)

                with spinner("[+] Fetching branches policies...", BLUE):
                    futures["BRANCH_POLICIES"] = pool.submit(fetch_branch_policies,ctx)

                with spinner("[+] Fetching pipeline access permissions onvariable groups...", BLUE):
                    futures["PIPELINE_VG_PERM"] = pool.submit(fetch_pipeline_access_perm_on_variable_groups, ctx)

                with spinner("[+] Fetching pipeline access permissions on service connections...", BLUE):
                    futures["PIPELINE_SC_PERM"] = pool.submit(fetch_pipeline_access_perm_on_sc, ctx)

                with spinner("[+] Fetching pipeline access permissions on agent queues...", BLUE):
                    futures["PIPELINE_AQ_PERM"] = pool.submit(fetch_pipeline_access_perm_on_agent_queues, ctx)

                with spinner("[+] Fetching agent pools permissions...", BLUE):
                    futures["AP_PERM"] = pool.submit(fetch_ap_permissions, ctx)

                with spinner("[+] Fetching agent queues permissions...", BLUE):
                    try:
                        futures["AGENT_QUEUES"].result()
                    except ValueError as e:
                        warn(f"Error getting variable group count from future obj : {e}")
                    finally:
                        futures["AQ_PERM"] = pool.submit(fetch_aq_permissions, ctx)

                with spinner("[+] Fetching feeds permissions at project level...",BLUE):
                    futures["FEEDS_PERM_PROJ"] = pool.submit(fetch_feeds_permissions_at_project_level, ctx)
                    futures["FEEDS_PERM_ORG"] = pool.submit(fetch_feeds_permissions_at_org_level, ctx)

            with spinner("[!] Finishing the rest of the unfinished fetch from the thread pool execution",YELLOW):
                get_remaining_results(futures)
    except Exception as e:
        warn(f"Error in thread pool executor : {e}")


def get_remaining_results(futures: dict):
    try:
        STATS.update(futures["USERS"].result())
        STATS.update(futures["SP"].result())
        STATS.update(futures["GROUP"].result()) #To remove and put before GROUP_PERM, when fetch_gp_perm
        STATS.update(futures["AGENTS"].result())
        STATS.update(futures["SC"].result())
        STATS.update(futures["BRANCH"].result())
        STATS.update(futures["ARTIFACTS"].result())

        futures["ORG_PERM"].result()
        futures["PROJ_PERM"].result()
        #futures["GROUP_PERM"].result()
        futures["REPOS_PERM"].result()
        futures["BRANCH_POLICIES"].result()
        futures["PIPE_PERM"].result()
        futures["VG_PERM"].result()
        futures["SC_PERM"].result()
        futures["PIPELINE_VG_PERM"].result()
        futures["PIPELINE_SC_PERM"].result()
        futures["PIPELINE_AQ_PERM"].result()
        futures["AP_PERM"].result()
        futures["AQ_PERM"].result()
        futures["FEEDS_PERM_PROJ"].result()
        futures["FEEDS_PERM_ORG"].result()
    except Exception as e:
        warn(f"Pool execution error {e}")
    finally:
        _print_stats()


def _print_stats():
    items = [
        ("Organizations",           "nbr_orgs"),
        ("Namespaces",              "nbr_ns"),
        ("Users",                   "nbr_users"),
        ("Service Principals",      "nbr_sp"),
        ("Groups",                  "nbr_groups"),
        ("Projects",                "nbr_projects"),
        ("Repos",                   "nbr_repos"),
        ("Branches",                "nbr_branches"),
        ("Deleted Repos",           "nbr_repos_deleted"),
        ("Pipelines",               "nbr_pipelines"),
        ("Agent Pools",             "nbr_agent_pools"),
        ("Agents",                  "nbr_agents"),
        ("Variable Groups",         "nbr_var_group"),
        ("Service Connections",     "nbr_service_connection"),
        ("Feeds",                   "nbr_feeds"),
        ("Artifacts",               "nbr_artifacts"),
    ]

    print("\n" + "=" * 52)
    print("  COLLECTION STATS")
    print("=" * 52)
    for label, key in items:
        val = STATS.get(key, "")
        print("  {:<30} {:>6}".format(label, str(val)))
    total = sum(v for v in STATS.values() if isinstance(v, (int, float)))
    print("=" * 52)
    print("  {:<30} {:>6}".format("TOTAL", total))
    print("=" * 52 + "\n")