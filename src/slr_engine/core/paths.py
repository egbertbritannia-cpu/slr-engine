"""Resolve data paths for filesystem access, including long Windows paths."""

import os
from pathlib import Path


def storage_path(path: Path) -> Path:
    resolved = Path(path).resolve()
    value = str(resolved)
    if os.name != "nt" or value.startswith("\\\\?\\"):
        return resolved
    if value.startswith("\\\\"):
        return Path("\\\\?\\UNC\\" + value[2:])
    return Path("\\\\?\\" + value)
