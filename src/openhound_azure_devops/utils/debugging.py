import itertools
import json
import sys
import threading
import time
from contextlib import contextmanager

BLUE = "\033[94m"
RESET = "\033[0m"
YELLOW = "\033[93m"
GREEN = "\033[32m"
RED = "\033[31m"

def info_json(data):
    print(f"{YELLOW}{json.dumps(data,indent=4)}{RESET}")
    print("\n")

def info(data):
    print(f"\n{BLUE}{data}{RESET}")

def warn(data):
    print(f"\n{YELLOW}{data}{RESET}")

@contextmanager
def spinner(message: str, color: str):
    stop = threading.Event()

    def _spin():
        for c in itertools.cycle("⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"):
            if stop.is_set():
                break
            sys.stderr.write(f"\r{color}{message} {c}{RESET}")
            sys.stderr.flush()
            time.sleep(0.1)
        sys.stderr.write(f"\r{color}{message} ✓{RESET}\n")
        sys.stderr.flush()

    t = threading.Thread(target=_spin, daemon=True)
    t.start()
    try:
        yield
    finally:
        stop.set()
        t.join()