"""Least-privilege scope recommender for coding agents."""
from .model import Scope, Session, Event
from .recommender import derive_scope, compare_scope, stability_check, is_credential_path, HARD_DENY_SEGMENTS
__all__ = ["Scope","Session","Event","derive_scope","compare_scope","stability_check","is_credential_path","HARD_DENY_SEGMENTS"]
__version__ = "0.1.0"
