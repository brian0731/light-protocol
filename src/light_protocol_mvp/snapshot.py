"""Workspace Snapshot & One-Click Rollback for '一步安，步步安'."""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

IGNORED_DIRS = {".git", ".node0", "__pycache__", "node_modules", ".pytest_cache", "exports"}


class SnapshotManager:
    """Create lightweight file snapshots and roll back safely within a workspace."""

    def __init__(self, workspace: Path | None = None, state_dir: Path | None = None) -> None:
        self.workspace = (workspace or Path.cwd()).resolve()
        self.snapshots_dir = ((state_dir or (self.workspace / ".node0")) / "snapshots").resolve()

    def create_snapshot(self, label: str = "manual") -> dict[str, Any]:
        safe_label = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in label)[:32]
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        snap_id = f"{stamp}_{safe_label}"
        snap_root = self.snapshots_dir / snap_id
        files_root = snap_root / "files"
        files_root.mkdir(parents=True, exist_ok=True)

        copied_files: list[str] = []
        for path in self.workspace.rglob("*"):
            rel = path.relative_to(self.workspace)
            if any(part in IGNORED_DIRS for part in rel.parts):
                continue
            if path.is_file():
                dest = files_root / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, dest)
                copied_files.append(rel.as_posix())

        manifest = {
            "id": snap_id,
            "label": label,
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "file_count": len(copied_files),
            "files": sorted(copied_files),
        }
        (snap_root / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return manifest

    def list_snapshots(self) -> list[dict[str, Any]]:
        if not self.snapshots_dir.is_dir():
            return []
        manifests: list[dict[str, Any]] = []
        for entry in sorted(self.snapshots_dir.iterdir(), reverse=True):
            manifest_file = entry / "manifest.json"
            if manifest_file.is_file():
                manifests.append(json.loads(manifest_file.read_text(encoding="utf-8")))
        return manifests

    def rollback(self, snap_id: str) -> dict[str, Any]:
        snap_root = self.snapshots_dir / snap_id
        manifest_file = snap_root / "manifest.json"
        files_root = snap_root / "files"
        if not manifest_file.is_file() or not files_root.is_dir():
            raise FileNotFoundError(f"Snapshot not found: {snap_id}")

        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        restored: list[str] = []
        for rel_str in manifest["files"]:
            src = files_root / rel_str
            dest = self.workspace / rel_str
            if src.is_file():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)
                restored.append(rel_str)

        return {
            "id": snap_id,
            "restored_count": len(restored),
            "restored_files": restored,
        }
