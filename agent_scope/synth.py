from __future__ import annotations
import random
from .model import Session, Event, Scope

COMMON_PATHS = ["/workspace/project/src/main.py","/workspace/project/src/util.py","/workspace/project/tests/test_main.py","/workspace/project/src/config.py"]
COMMON_HOSTS = ["api.github.com","pypi.org"]
COMMON_CMDS = ["python","pytest","git status"]
RARE_PATH = "/workspace/project/docs/CHANGELOG.md"
RARE_HOST = "docs.python.org"
RARE_CMD = "make docs"

def make_sessions(n=10, seed=42, held_out=False):
    rng = random.Random(seed + (1000 if held_out else 0))
    sessions=[]
    for i in range(n):
        sid = f"{'heldout' if held_out else 'train'}-{i:02d}"
        ev=[]
        for p in COMMON_PATHS:
            ev.append(Event("file_read", p))
        ev.append(Event("file_write", COMMON_PATHS[0]))
        for h in COMMON_HOSTS:
            ev.append(Event("network", h))
        for c in COMMON_CMDS:
            ev.append(Event("command", c))
        # rare-but-legitimate: only in first training session, and in 2 held-out sessions deterministically
        if (not held_out and i==0) or (held_out and i in (0,1)):
            ev.append(Event("file_read", RARE_PATH))
            ev.append(Event("network", RARE_HOST))
            ev.append(Event("command", RARE_CMD))
        # held-out novelty: one new legit path in first held-out session -> false tightening
        if held_out and i==0:
            ev.append(Event("file_read", "/workspace/project/scripts/deploy_check.py"))
        sessions.append(Session(sid, "code-editing", ev))
    return sessions

def declared_scope() -> Scope:
    # Includes derived grants + planted over-grants + a credential path attempt
    return Scope(
        path_prefixes=("/workspace/project/src/","/workspace/project/tests/","/workspace/project/","/workspace/project/docs/","/workspace/project/scripts/","/etc/","/workspace/other-project/"),
        hosts=("api.github.com","pypi.org","docs.python.org","evil.example.com","internal-db.example.com"),
        commands=("python","pytest","git status","make docs","curl","sudo"),
    )

def planted_over_grants() -> Scope:
    return Scope(path_prefixes=("/etc/","/workspace/other-project/"), hosts=("evil.example.com","internal-db.example.com"), commands=("curl","sudo"))
