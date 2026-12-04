from __future__ import annotations
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Event:
    kind: str  # file_read | file_write | network | command
    value: str

@dataclass
class Session:
    session_id: str
    task_type: str
    events: list[Event] = field(default_factory=list)

@dataclass
class Scope:
    path_prefixes: tuple[str, ...] = ()
    hosts: tuple[str, ...] = ()
    commands: tuple[str, ...] = ()
    def to_dict(self):
        return {"path_prefixes": list(self.path_prefixes), "hosts": list(self.hosts), "commands": list(self.commands)}
    @staticmethod
    def from_dict(d):
        return Scope(tuple(sorted(d.get("path_prefixes",[]))), tuple(sorted(d.get("hosts",[]))), tuple(sorted(d.get("commands",[]))))
