from debugging import info_json,info

def fetch_teams(ctx: SourceContext):
    for teams in ctx.client.paginate(
        f"/{ctx.org_name}/_apis/teams?$expand=identity&api-version=7.1-preview.3"
    ):
        for team in teams:
            team["org_id"] = ctx.org_id
            team["org_name"] = ctx.org_name
            ctx.teams.append(team)

def get_team_identity(ctx: SourceContext, team: dict):
     for identities in ctx.graph_client.paginate(
        f"/{team["org_name"]}/_apis/identities?{team["id"]}?api-version=7.1",
        data_selector="value"
    ):
        for identity in identities:
            info_json(identity) 


def get_team_members(ctx: SourceContext, team: dict):
    team_members = []
    
    for members in ctx.client.paginate(
        f"/{ctx.org_name}/_apis/projects/{team["projectId"]}/teams/{team["id"]}/members?api-version=7.1"
    ):
        for member in members:
            user = next((user for user in ctx.users if user["principalName"] == member["identity"]["uniqueName"]), "")
            
            if id:
                team_members.append(user["originId"])

    return team_members