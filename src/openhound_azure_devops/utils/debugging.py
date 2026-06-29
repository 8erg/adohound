import json
import logging

BLUE = "\033[94m"
RESET = "\033[0m"
YELLOW = "\033[93m"
LOGGER = logging.getLogger(__name__)

def info_json(data):
    print(f"{YELLOW}{json.dumps(data,indent=4)}{RESET}")

def info(data):
    print(f"{YELLOW}{data}{RESET}")