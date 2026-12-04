#!/usr/bin/env python3
import json, sys
sys.path.insert(0, ".")
# allow running from repo root or evals/
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from agent_scope.evaluate import run_evals
if __name__ == "__main__":
    result = run_evals()
    print(json.dumps(result, indent=2, sort_keys=True))
