from debugging import info_json

def fetch_orgs(ctx: SourceContext):
    for orgs in ctx.org_management_client.paginate(
        f"/_apis/accounts"
    ):
        for org in orgs:
            ctx.orgs.append(org)