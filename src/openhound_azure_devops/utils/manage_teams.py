from debugging import info_json,info
from continuation_token_paginator import ContinuationTokenPaginator

PAGINATOR = ContinuationTokenPaginator()

def fetch_teams(ctx: SourceContext):
    try:
        for teams in ctx.client.paginate(
            f"/{ctx.org_name}/_apis/teams?$expand=identity",
            paginator=PAGINATOR
        ):
            for team in teams:
                team["org_id"] = ctx.org_id
                team["org_name"] = ctx.org_name
                ctx.teams.append(team)
    except Exception as e:
        status = e.response.status_code if hasattr(e, 'response') else 'N/A'
        info(f"fetch_teams {ctx.org_name}: HTTP {status}")


def is_team(teams:list, group: dict):
    team_ids = {team["id"] for team in teams}
    return True if group["originId"] in team_ids else False

def set_descriptor_for_team(groups: [], team: dict):
    for group in groups:
        if group["originId"] == team["id"]:
            team["descriptor"] = group["descriptor"]

def get_team_members(ctx: SourceContext, team: dict):
    team_members = []
    
    try:
        for members in ctx.client.paginate(
            f"/{ctx.org_name}/_apis/projects/{team["projectId"]}/teams/{team["id"]}/members?api-version=7.1",
            paginator=PAGINATOR
        ):

            for member in members:
                info(member["identity"])
                user = next((user for user in ctx.users if user["principalName"] == member["identity"]["uniqueName"]), "")
                if id:
                    team_members.append(user["originId"])
    except Exception as e:
        status = e.response.status_code if hasattr(e, 'response') else 'N/A'
        info(f"get_team_members {ctx.org_name}/{team['id']}: HTTP {status}")

    return team_members