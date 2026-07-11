from debugging import info_json,info

def fetch_teams(ctx: SourceContext):
    for teams in ctx.client.paginate(
        f"/{ctx.org_name}/_apis/teams?$expand=identity"
    ):
        for team in teams:
            team["org_id"] = ctx.org_id
            team["org_name"] = ctx.org_name
            ctx.teams.append(team)


def is_team(teams:[],group: dict):
    team_ids = {team["id"] for team in teams}
    return True if group["originId"] in team_ids else False

def set_descriptor(ctx: SourceContext, team: dict):
    for group in ctx.groups:
        if group["originId"] == team["id"]:
            team["descriptor"] = group["descriptor"]

def get_team_members(ctx: SourceContext, team: dict):
    team_members = []
    
    for members in ctx.client.paginate(
        f"/{ctx.org_name}/_apis/projects/{team["projectId"]}/teams/{team["id"]}/members?api-version=7.1"
    ):

        for member in members:
            info(member["identity"])
            user = next((user for user in ctx.users if user["principalName"] == member["identity"]["uniqueName"]), "")
            if id:
                team_members.append(user["originId"])

    return team_members