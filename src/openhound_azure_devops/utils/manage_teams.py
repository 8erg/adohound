from debugging import info_json,info
from continuation_token_paginator import ContinuationTokenPaginator

PAGINATOR = ContinuationTokenPaginator()

def fetch_teams(ctx):
    try:
        for teams in ctx.client.paginate(
            f"/{ctx.org_name}/_apis/teams?$expand=identity",
            paginator=PAGINATOR
        ):
            for team in teams:
                ctx.teams.append(team)
    except Exception as e:
        response = getattr(e, "response", None)
        if response is not None:
            status = response.status_code
            info(f"fetch_teams {ctx.org_name}: HTTP {status}")
        info(e)


def is_team(teams:list, group: dict):
    team_ids = {team.get("id","") for team in teams}
    return True if group.get("originId") in team_ids else False


def set_descriptor_for_team(groups: list, team: dict):
    for group in groups:
        if group.get("originId") == team("id"):
            team["descriptor"] = group.get("descriptor")
