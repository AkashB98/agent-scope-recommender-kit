from __future__ import annotations
import posixpath
from collections import Counter
from .model import Scope, Session

HARD_DENY_SEGMENTS = (".ssh", ".aws", ".gnupg")

def is_credential_path(path: str) -> bool:
    parts = [p for p in path.replace("\\","/").split("/") if p]
    return any(seg in parts for seg in HARD_DENY_SEGMENTS)

def generalize_path(path: str) -> str:
    """Generalize a file path to its directory prefix (trailing slash)."""
    p = path.replace("\\","/")
    d = posixpath.dirname(p)
    if not d:
        d = "/"
    if not d.endswith("/"):
        d += "/"
    return d

def _observed(session_list):
    paths, hosts, cmds = Counter(), Counter(), Counter()
    for s in session_list:
        for e in s.events:
            if e.kind in ("file_read","file_write"):
                if is_credential_path(e.value):
                    continue
                paths[generalize_path(e.value)] += 1
            elif e.kind == "network":
                hosts[e.value] += 1
            elif e.kind == "command":
                cmds[e.value] += 1
    return paths, hosts, cmds

def derive_scope(sessions: list[Session]) -> Scope:
    paths, hosts, cmds = _observed(sessions)
    return Scope(tuple(sorted(paths)), tuple(sorted(hosts)), tuple(sorted(cmds)))

def compare_scope(derived: Scope, declared: Scope, sessions: list[Session]) -> dict:
    """Report over-grants (unused) and single-use grants. No violation framing."""
    paths, hosts, cmds = _observed(sessions)
    # unused: declared grant covering no observed access
    unused_paths = [p for p in declared.path_prefixes if not any(obs == p or obs.startswith(p) for obs in paths)]
    unused_hosts = [h for h in declared.hosts if h not in hosts]
    unused_cmds = [c for c in declared.commands if c not in cmds]
    # single-use: observed exactly once
    single_paths = sorted([p for p,c in paths.items() if c==1])
    single_hosts = sorted([h for h,c in hosts.items() if c==1])
    single_cmds = sorted([c for c,cnt in cmds.items() if cnt==1])
    return {
        "unused_grants": {"path_prefixes": sorted(unused_paths), "hosts": sorted(unused_hosts), "commands": sorted(unused_cmds)},
        "single_use_grants": {"path_prefixes": single_paths, "hosts": single_hosts, "commands": single_cmds},
        "counts": {"path_prefixes": dict(sorted(paths.items())), "hosts": dict(sorted(hosts.items())), "commands": dict(sorted(cmds.items()))},
    }

def _covered(event, scope: Scope) -> bool:
    if event.kind in ("file_read","file_write"):
        if is_credential_path(event.value):
            return False  # hard-deny: never covered, by design
        g = generalize_path(event.value)
        return any(g == p or g.startswith(p) for p in scope.path_prefixes)
    if event.kind == "network":
        return event.value in scope.hosts
    if event.kind == "command":
        return event.value in scope.commands
    return False

def stability_check(derived: Scope, held_out: list[Session]) -> dict:
    total=0; denied=0; denied_items=[]
    for s in held_out:
        for e in s.events:
            if e.kind in ("file_read","file_write") and is_credential_path(e.value):
                continue  # excluded: hard-deny paths are not legit accesses for this metric
            total+=1
            if not _covered(e, derived):
                denied+=1
                denied_items.append(f"{e.kind}:{e.value}")
    rate = (denied/total) if total else 0.0
    return {"total": total, "denied": denied, "false_tightening_rate": round(rate,4), "denied_items": sorted(denied_items)}
