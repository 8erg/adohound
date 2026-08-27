from dlt.extract.source import DltSource
from openhound.core.app import OpenHound
from openhound.core.collect import CollectContext
from openhound.core.convert import ConvertContext
from openhound.core.preproc import PreProcContext

from .lookup import ADOLookup
from .transforms import transforms

app = OpenHound("azure_devops", source_kind="ADO", help="OpenGraph collector for Azure DevOps")


@app.collect()
def collect(ctx: CollectContext) -> DltSource:
    from .source import source as azure_devops_source

    return azure_devops_source()


@app.preproc(transformer=transforms)
def preproc(ctx: PreProcContext) -> dict[str, str]:
    return {
        "organizations": "organizations",
        "users": "users",
        "groups": "groups",
        "repos" : "repos",
        "projects": "projects",
        "branches" : "branches",
        "branch_policies" : "branch_policies",
        "pipelines": "pipelines",
        "agent_pools" : "agent_pools",
        "agent_queues" : "agent_queues",
        "agents" : "agents",
        "variable_groups": "variable_groups",
        "service_principals": "service_principals",
        "service_connections" : "service_connections",
        "feeds" : "feeds",
        "artifacts" : "artifacts"
    }


@app.convert(lookup=ADOLookup)
def convert(ctx: ConvertContext) -> tuple[DltSource, dict]:
    from .source import source as azure_devops_source
    
    environment_id = "ADO"
    return azure_devops_source(), {"environmentid": environment_id}
