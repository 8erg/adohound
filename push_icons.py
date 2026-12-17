#!/usr/bin/env python3
"""Push custom node icons to BloodHound.
Usage: UV_PROJECT_ENVIRONMENT=/tmp/openhound-venv uv run push_icons.py <BLOODHOUND_URL> <JWT_TOKEN>
"""
import json
import sys
import urllib3
import requests

urllib3.disable_warnings()

if len(sys.argv) < 3:
    print("Usage: push_icons.py <BLOODHOUND_URL> <JWT_TOKEN>")
    sys.exit(1)

base_url = sys.argv[1].rstrip("/")
token = sys.argv[2]

with open("custom_icons.json") as f:
    data = json.load(f)

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
}

for kind_name, config in data["custom_types"].items():
    body_put = {"config": config}
    body_post = {"custom_types": {kind_name: config}}
    url_put = f"{base_url}/api/v2/custom-nodes/{kind_name}"
    url_post = f"{base_url}/api/v2/custom-nodes"

    resp = requests.put(url_put, headers=headers, json=body_put, verify=False)
    if resp.status_code == 200:
        print(f"OK    {kind_name}: {config['icon']['name']} ({config['icon']['color']})")
    elif resp.status_code == 404:
        resp = requests.post(url_post, headers=headers, json=body_post, verify=False)
        if resp.status_code in (201, 200):
            print(f"OK    {kind_name}: {config['icon']['name']} ({config['icon']['color']})")
        else:
            print(f"FAIL  {kind_name}: {resp.status_code} {resp.text}")
    else:
        print(f"FAIL  {kind_name}: {resp.status_code} {resp.text}")