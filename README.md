# adohound

OpenGraph collector for Azure DevOps. It enumerates the organization structure,
users, groups, projects, pipelines, agent pools, environments, artifacts,
repositories, variable groups, service connections, and their relationships
into a BloodHound-compatible graph.

---

## Installation

```bash
git clone https://github.com/8erg/adohound.git
cd adohound
pip install .
```

## Prerequisites

- An **Azure DevOps Personal Access Token (PAT)** with read access to the
  organization. Generate one at:
  `https://dev.azure.com/{ORG}/_usersSettings/tokens`
- The **organization name** (e.g. `myorg` in `dev.azure.com/myorg`).
  The collector uses the PAT to discover and enumerate all organizations
  accessible to the user, not just the one provided.

## Usage

```bash
# Collect
openhound collect azure_devops <output_dir>

# Preprocess
openhound preprocess azure_devops ./<output_dir>/azure_devops ./<file>.duckdb

# Convert
openhound convert azure_devops ./<output_dir>/azure_devops ./<conversion_dir>
```

















