from dataclasses import dataclass
from typing import NewType

ProjectId = NewType("ProjectId", str)


@dataclass(frozen=True)
class ProjectSummary:
    id: ProjectId
    title: str
