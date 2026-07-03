import json
import logging

BLUE = "\033[94m"
RESET = "\033[0m"
YELLOW = "\033[93m"
GREEN = "\033[32m"

def info_json(data):
    print(f"{YELLOW}{json.dumps(data,indent=4)}{RESET}")
    print("\n")

def info(data):
    print(f"{GREEN}{data}{RESET}")
    print("\n")