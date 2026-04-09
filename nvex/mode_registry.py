from __future__ import annotations

import json
from pathlib import Path

from nvex.models import ModeVersion


class ModeRegistry:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("[]\n", encoding="utf-8")

    def list_modes(self) -> list[ModeVersion]:
        payload = json.loads(self.path.read_text(encoding="utf-8"))
        return [ModeVersion.model_validate(item) for item in payload]

    def save_modes(self, modes: list[ModeVersion]) -> None:
        serialized = [mode.model_dump(mode="json") for mode in modes]
        self.path.write_text(json.dumps(serialized, indent=2) + "\n", encoding="utf-8")

    def register_candidate(self, mode_name: str, source_clusters: list[str]) -> ModeVersion:
        modes = self.list_modes()
        next_version = len([mode for mode in modes if mode.mode_name == mode_name]) + 1
        candidate = ModeVersion(
            mode_name=mode_name,
            version=f"v{next_version}",
            status="candidate",
            source_clusters=source_clusters,
        )
        modes.append(candidate)
        self.save_modes(modes)
        return candidate

    def promote(self, mode_name: str, version: str) -> ModeVersion:
        modes = self.list_modes()
        promoted: ModeVersion | None = None
        for mode in modes:
            if mode.mode_name == mode_name:
                mode.status = "archived" if mode.version != version else "active"
                if mode.version == version:
                    promoted = mode
        if promoted is None:
            raise ValueError(f"Mode {mode_name}:{version} not found")
        self.save_modes(modes)
        return promoted
