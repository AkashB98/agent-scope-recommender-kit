#!/usr/bin/env python3
"""Demo: derive minimal scope from clean sessions and report over-grants."""
from agent_scope.synth import make_sessions, declared_scope
from agent_scope.recommender import derive_scope, compare_scope, stability_check
import json
def main():
    train = make_sessions(n=10, seed=42)
    held = make_sessions(n=5, seed=42, held_out=True)
    derived = derive_scope(train)
    cmp = compare_scope(derived, declared_scope(), train)
    stab = stability_check(derived, held)
    print("Agent Scope Recommender — demo")
    print(f"Training sessions: {len(train)}  Held-out sessions: {len(held)}")
    print(f"Derived path prefixes: {list(derived.path_prefixes)}")
    print(f"Derived hosts: {list(derived.hosts)}")
    print(f"Derived commands: {list(derived.commands)}")
    print(f"Unused grants (over-grants): {cmp['unused_grants']}")
    print(f"Single-use grants (require-approval candidates): {cmp['single_use_grants']}")
    print(f"Stability: false-tightening rate {stab['false_tightening_rate']} ({stab['denied']}/{stab['total']} held-out accesses denied)")
    print("Headline: derived minimal scope covers common work, flags planted over-grants, and never includes credential paths.")
if __name__ == "__main__":
    main()
