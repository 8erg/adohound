# AdoHound

<p align="center">
  <img src="img/logo.png" width="300" alt="Agent-Hound Logo"/>
</p>

<p align="center"><strong>Discover Attack Paths in Azure DevOps & Protect Your Organization</strong></p>

<p align="center">
  <a href="https://bloodhound.specterops.io/opengraph/overview"><img src="https://img.shields.io/badge/BloodHound-OpenGraph-E31B23" alt="BloodHound OpenGraph"/></a>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&amp;logoColor=white" alt="Python 3.13+"/></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT"/></a>
</p>


**AdoHound** is a BloodHound OpenGraph collector for **Azure DevOps**. The collector is designed to map the structure and permission of your organization into a navigable attack‑path graph.


> To understand more about the differents nodes and edges, go read `SCHEMA.md`

## Installation

```bash
git clone https://github.com/8erg/adohound.git
cd adohound
uv venv --python <version>
uv pip install .
uv pip install openhound
```

## Prerequisites

- An **Azure DevOps Personal Access Token (PAT)** with read access to the
  organization. Generate one at:
  `https://dev.azure.com/{ORG}/_usersSettings/tokens`

- The **organization name** (e.g. `myorg` in `dev.azure.com/myorg`).
  The collector uses the PAT to discover and enumerate all organizations
  accessible to the user, not just the one provided. So make sure to generate a PAT that has User Profile Read, so that it can fetch the organization and also select `All accessible organization` or you can also set `org_name` in `.dlt/secrets.toml`
 
## Configuration

Create a `.dlt/` directory at the project root with two files:

### `.dlt/config.toml`

```toml
[runtime]
log_level = "INFO"
log_rotate_when = "midnight"
log_interval = 1

[extract]
workers = 4

[sources.source.azure_devops.extract]
workers = 2

[normalize]
workers = 4

[load]
delete_completed_jobs = true
truncate_staging_dataset = true
workers = 2
```

### `.dlt/secrets.toml`

```toml
[sources.source.azure_devops]
org_name = "<org_name>"
token = "<your-azure-devops-pat>"
```

The full layout:

```
adohound/
├── .dlt/
│   ├── config.toml
│   └── secrets.toml
├── src/
│   └── ...
├── pyproject.toml
└── README.md
```

## Usage


<p align="center">
  <a href="img/example.png"><img src="img/example.png" alt="BloodHound CE view showing Agent-Hound sources, built-in tools, MCP servers and their advertised tools, and local assets" width="100%"/></a>
</p>

```bash
# Collect
openhound collect azure_devops <output_dir>

# Preprocess
openhound preprocess azure_devops ./<output_dir>/azure_devops ./<file>.duckdb

# Convert
openhound convert azure_devops ./<output_dir>/azure_devops ./<conversion_dir>
```

> after modifying the code make an `uv pip install .` so the effect takes place


## Import queries

```
jq -c '.[]' import_queries.json | while read q; do curl -X POST "https://<bloodhound-url>/api/v2/saved-queries" -H "Authorization: Bearer <JWT_TOKEN>" -H "Content-Type: application/json" -d "$q"; done
```

## Import the icons

> The script is already is set to take in the `custom_icons.json` by default

```sh
python push_icons.py <BLOODHOUND_URL> <JWT_TOKEN>
```

## To test out the collector

- You can generate users,groups,etc... with `az cli`
- add an extension in order to dump them directly in azure devops : `az extension add --name azure-devops`

## Limitations/Issues

- I've added threading with `pool_execution` that enables the collector to keep fetching other resources (in parallel), because some are dependent on other resources to be fetched and they could slow down the collection

- I've disabled the listing of group permissions as in my test it would go on recursively based on the numbers of groups and the group permissions on other groups are not really an interesting attack paths, but you can enable it by uncommenting line `124-128` in `pool_execution`

- the collector can be even more efficient if you add more threading at the right steps of execution

- the service connection have an hybrid edge with azure, but there's the possibility for many more, that i've yet to implement

- the hybrid edges (Azure) with some nodes might not be working well as some where made by linking to a variable field


## To customize or improve it

- for the **collect**, the `pool_execution` is where you the function `run_fetch_with_pool` that are used for the collection part so in other words the calls to the `API`

- in the `utils` folder i've put the files that are responsible to deal with each nodes and these are called in `pool_execution`

- for the **preprocess**, it'll be what you put in the yield for the different nodes (ex: get_groups, get_users), the `preprocess` also maps the edges in duckdb, if you take `user.py` for example you'll see the relations, so when user is yield it'll map out the edges

- then for the **convert**, it'll simply convert these relations into the format required to be ingested by bloodhound

> When updating they might be hidden features (collector crashing) that are related to the `OpenHound` framework, so you might need to rely on agent skills that `OpenHound` provide when you create a new collector, which will have the explanation for the framework. I've removed it in my case, but you can always get it back:)





















