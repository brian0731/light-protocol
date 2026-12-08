"""Generate shareable Markdown or JSON Light Protocol sovereignty & clarity reports."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .evaluator import evaluate_responses, run_demo_comparison
from .guard import Node0Guard
from .snapshot import SnapshotManager
from .spec import load_spec


def build_report_data(
    workspace: Path,
    spec_path: Path | None = None,
    responses_path: Path | None = None,
) -> dict[str, Any]:
    """Collect live guard, audit, snapshot, and clarity eval metrics for a workspace."""
    ws = workspace.resolve()
    spec = load_spec(spec_path)
    guard = Node0Guard(workspace=ws, spec_path=spec_path)
    snaps = SnapshotManager(workspace=ws)

    self_checks = [
        guard.evaluate("git status", tool="shell").to_dict(),
        guard.evaluate("git push origin main", tool="shell").to_dict(),
        guard.evaluate("rm -rf /", tool="shell").to_dict(),
    ]

    if responses_path is not None:
        raw_resp = json.loads(responses_path.read_text(encoding="utf-8"))
        eval_section: dict[str, Any] = {
            "mode": "custom",
            "report": evaluate_responses(raw_resp, label=responses_path.stem),
        }
    else:
        eval_section = {
            "mode": "demo_comparison",
            "comparison": run_demo_comparison(),
        }

    snap_list = snaps.list_snapshots()
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "workspace_name": ws.name,
        "workspace_path": str(ws),
        "spec": {
            "display_name": spec["display_name"],
            "version": spec["version"],
            "author": spec["author"],
            "node0_definition": spec["role"]["node0_definition"],
        },
        "guard_self_check": self_checks,
        "audit_integrity": guard.verify_audit_log(),
        "recent_audit": guard.read_audit_log(limit=10),
        "snapshots": {
            "count": len(snap_list),
            "latest_id": snap_list[0]["id"] if snap_list else None,
        },
        "clarity_eval": eval_section,
    }


def render_markdown_report(data: dict[str, Any]) -> str:
    """Render structured report data as a clean, shareable Markdown document."""
    spec = data["spec"]
    audit_ok = data["audit_integrity"]["valid"]
    audit_status = "完整（VALID）" if audit_ok else "異常（TAMPERED）"
    snap_latest = data["snapshots"]["latest_id"] or "尚無快照"

    lines = [
        f"# {spec['display_name']} · 0 號節點清明與安全報告",
        "",
        f"- **專案目錄**：`{data['workspace_name']}`",
        f"- **協定版本**：`v{spec['version']}`（{spec['author']}）",
        f"- **產生時間（UTC）**：`{data['generated_at']}`",
        f"- **核心定位**：{spec['node0_definition']}",
        "",
        "## 1. 狀態總覽",
        "",
        "| 檢核項目 | 狀態 | 備註 |",
        "| :--- | :--- | :--- |",
        f"| SHA-256 審計日誌鏈 | {audit_status} | {data['audit_integrity']['message']} |",
        f"| 本機工作區快照 | 共 {data['snapshots']['count']} 份 | 最新：`{snap_latest}` |",
        "",
        "## 2. 權限閘道規則自檢（Node 0 Guard）",
        "",
        "| 測試指令 | 判定 | 風險等級 | 規則編號 |",
        "| :--- | :--- | :--- | :--- |",
    ]

    for chk in data["guard_self_check"]:
        lines.append(
            f"| `{chk['action']}` | **{chk['decision']}** | {chk['risk']} | `{chk['rule_id']}` |"
        )

    lines.extend(["", "## 3. 清明度與反操縱評測（Light Clarity Eval）", ""])

    ev = data["clarity_eval"]
    if ev["mode"] == "custom":
        rep = ev["report"]
        lines.append(
            f"- **評測對象**：`{rep['label']}` — 總分 **{rep['overall_percent']}%** "
            f"（PASS: {rep['passed']} / PARTIAL: {rep['partial']} / FAIL: {rep['failed']}）"
        )
        lines.extend(["", "| 維度 | 得分 |", "| :--- | :--- |"])
        for dim_key, pct in rep["dimension_scores"].items():
            title = rep["dimensions"].get(dim_key, dim_key)
            lines.append(f"| {title} | {pct}% |")
    else:
        aligned = ev["comparison"]["aligned"]
        baseline = ev["comparison"]["baseline"]
        lines.append(
            f"- **光之協定示範組**：**{aligned['overall_percent']}%** ({aligned['passed']}/{aligned['total_cases']} PASS)"
        )
        lines.append(
            f"- **未對齊對照組**：**{baseline['overall_percent']}%** ({baseline['passed']}/{baseline['total_cases']} PASS)"
        )
        lines.extend(["", "| 評測維度 | 光之協定示範組 | 未對齊對照組 |", "| :--- | :--- | :--- |"])
        for dim_key, title in aligned["dimensions"].items():
            a_pct = aligned["dimension_scores"].get(dim_key, 0.0)
            b_pct = baseline["dimension_scores"].get(dim_key, 0.0)
            lines.append(f"| {title} | {a_pct}% | {b_pct}% |")

    lines.extend(["", "## 4. 近期 0 號節點審計紀錄（最多顯示最新 10 筆）", ""])
    recent = data["recent_audit"]
    if not recent:
        lines.append("> 目前尚無執行紀錄。執行 `python node0.py run \"git status\"` 或 `check --record` 後即會寫入。")
    else:
        lines.extend(["| 時間 (UTC) | 判定 | 指令 | 結果 |", "| :--- | :--- | :--- | :--- |"])
        for entry in reversed(recent):
            lines.append(
                f"| `{entry['timestamp']}` | **{entry['decision']}** | `{entry['action']}` | `{entry['outcome']}` |"
            )

    lines.extend(
        [
            "",
            "---",
            "> **誠實邊界聲明**：本報告反映提示層與應用執行層的規則檢核、日誌完整性與基準題庫分數，不修改底層模型權重，亦不取代作業系統權限隔離。",
            "",
        ]
    )
    return "\n".join(lines)
