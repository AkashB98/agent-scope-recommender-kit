from __future__ import annotations
from .recommender import derive_scope, compare_scope, stability_check
from .synth import make_sessions, declared_scope, planted_over_grants

def _flat(scope_dict):
    out=set()
    for k,v in scope_dict.items():
        for item in v:
            out.add(f"{k}:{item}")
    return out

def run_evals():
    train = make_sessions(n=10, seed=42, held_out=False)
    held = make_sessions(n=5, seed=42, held_out=True)
    declared = declared_scope()
    planted = planted_over_grants()
    derived = derive_scope(train)
    cmp = compare_scope(derived, declared, train)
    stab = stability_check(derived, held)
    predicted = _flat(cmp["unused_grants"])
    # Note: /workspace/project/scripts/ is also unused in train but appears in held-out; it is a true unused-in-train grant.
    # For P/R we score against planted set: predicted planted hits vs all predicted that are in declared-but-unused universe.
    # Universe = all declared grants unused in train = predicted itself, so precision is defined vs planted subset:
    # We report precision as planted_hits / predicted, recall as planted_hits / planted_total.
    planted_set = {f"path_prefixes:{p}" for p in planted.path_prefixes} | {f"hosts:{h}" for h in planted.hosts} | {f"commands:{c}" for c in planted.commands}
    hits = predicted & planted_set
    precision = round(len(hits)/len(predicted),4) if predicted else 0.0
    recall = round(len(hits)/len(planted_set),4) if planted_set else 0.0
    # Rare-but-legit should be in derived and flagged single-use
    single = _flat(cmp["single_use_grants"])
    rare_present = "/workspace/project/docs/" in derived.path_prefixes and "docs.python.org" in derived.hosts
    return {
        "derived_scope": derived.to_dict(),
        "unused_grants": cmp["unused_grants"],
        "single_use_grants": cmp["single_use_grants"],
        "over_grant_precision": precision,
        "over_grant_recall": recall,
        "planted_over_grants_found": sorted(hits),
        "rare_legit_in_derived": rare_present,
        "stability": stab,
    }
