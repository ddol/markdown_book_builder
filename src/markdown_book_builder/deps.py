from __future__ import annotations

import shutil
from dataclasses import dataclass


@dataclass(frozen=True)
class DependencyStatus:
    name: str
    found: bool
    path: str | None
    required: bool = True


def check_dependencies(engine: str = "xelatex", index_tool: str = "makeindex") -> list[DependencyStatus]:
    names = ["pandoc", "latexmk", engine, "biber", index_tool]
    statuses = [probe(name) for name in names]
    alternate_index = "xindy" if index_tool == "makeindex" else "makeindex"
    alternate = probe(alternate_index, required=False)
    if not statuses[-1].found and alternate.found:
        statuses[-1] = DependencyStatus(index_tool, True, f"alternate available: {alternate.path}")
    else:
        statuses.append(alternate)
    return statuses


def probe(name: str, required: bool = True) -> DependencyStatus:
    path = shutil.which(name)
    return DependencyStatus(name=name, found=path is not None, path=path, required=required)


def missing_required(statuses: list[DependencyStatus]) -> list[DependencyStatus]:
    return [status for status in statuses if status.required and not status.found]

