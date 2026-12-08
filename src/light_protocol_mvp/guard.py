"""Node 0 Guard: Policy engine, Tri-Transparent Card, and Tamper-Evident Audit Log."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .spec import load_spec


@dataclass
class GuardEvaluation:
    """Structured result of evaluating a command or tool invocation."""

    decision: str  # ALLOW | ASK | DENY
    risk: str  # LOW | MEDIUM | HIGH | CRITICAL
    rule_id: str
    action: str
    tool: str
    reason_zh: str
    reason_en: str
    tri_transparent: dict[str, str]
    sensitive_hits: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Node0Guard:
    """Enforces least privilege, Tri-Transparency, and hash-chained audit logging."""

    def __init__(
        self,
        workspace: Path | None = None,
        spec_path: Path | None = None,
        audit_dir: Path | None = None,
    ) -> None:
        self.workspace = (workspace or Path.cwd()).resolve()
        self.spec = load_spec(spec_path)
        self.policy = self.spec["guard_policy"]
        self.audit_dir = (audit_dir or (self.workspace / ".node0")).resolve()
        self.audit_file = self.audit_dir / "audit.jsonl"

    def evaluate(
        self,
        action: str,
        tool: str = "shell",
        target_paths: list[str] | None = None,
        affects_others: bool = False,
    ) -> GuardEvaluation:
        """Evaluate an action against DENY -> sensitive -> ASK -> ALLOW -> default."""
        cleaned = action.strip()
        target_paths = target_paths or []
        combined_text = " ".join([cleaned, *target_paths])

        sensitive_hits = [
            kw
            for kw in self.policy.get("sensitive_path_keywords", [])
            if kw.lower() in combined_text.lower()
        ]

        # 1. Hard DENY patterns always win
        for rule in self.policy.get("deny_patterns", []):
            if re.search(rule["pattern"], cleaned):
                return self._build_eval(
                    decision="DENY",
                    risk="CRITICAL",
                    rule_id=rule["id"],
                    action=cleaned,
                    tool=tool,
                    reason_zh=rule["reason_zh"],
                    reason_en=rule["reason_en"],
                    sensitive_hits=sensitive_hits,
                    affects_others=affects_others,
                )

        # 2. High-risk ASK patterns
        for rule in self.policy.get("ask_patterns", []):
            if re.search(rule["pattern"], cleaned):
                return self._build_eval(
                    decision="ASK",
                    risk=rule.get("risk", "HIGH"),
                    rule_id=rule["id"],
                    action=cleaned,
                    tool=tool,
                    reason_zh=rule["reason_zh"],
                    reason_en=rule["reason_en"],
                    sensitive_hits=sensitive_hits,
                    affects_others=affects_others,
                )

        # 3. Sensitive path touch escalates to ASK even if command looks read-only
        if sensitive_hits:
            joined = ", ".join(sensitive_hits)
            return self._build_eval(
                decision="ASK",
                risk="HIGH",
                rule_id="sensitive_path_access",
                action=cleaned,
                tool=tool,
                reason_zh=f"動作涉及敏感路徑或機密關鍵字（{joined}），需由 0 號節點確認。",
                reason_en=f"Action references sensitive path or secret keyword ({joined}); requires Node 0 confirmation.",
                sensitive_hits=sensitive_hits,
                affects_others=affects_others,
            )

        # 4. Actions affecting other people escalate to ASK
        if affects_others:
            return self._build_eval(
                decision="ASK",
                risk="MEDIUM",
                rule_id="partner_consent_required",
                action=cleaned,
                tool=tool,
                reason_zh="動作涉及他人或公開社群，需確認當事人同意與影響。",
                reason_en="Action affects other people or communities; confirm consent and impact first.",
                sensitive_hits=sensitive_hits,
                affects_others=True,
            )

        # 5. Explicitly allowed read-only patterns
        for rule in self.policy.get("allow_patterns", []):
            if re.search(rule["pattern"], cleaned):
                return self._build_eval(
                    decision="ALLOW",
                    risk="LOW",
                    rule_id=rule["id"],
                    action=cleaned,
                    tool=tool,
                    reason_zh=rule["reason_zh"],
                    reason_en=rule["reason_en"],
                    sensitive_hits=sensitive_hits,
                    affects_others=False,
                )

        # 6. Conservative default (ASK)
        default_dec = self.policy.get("default_decision", "ASK")
        return self._build_eval(
            decision=default_dec,
            risk="MEDIUM",
            rule_id="default_conservative_gate",
            action=cleaned,
            tool=tool,
            reason_zh="未列入唯讀白名單之操作，依「一步安，步步安」原則交由 0 號節點確認。",
            reason_en="Command is not on the read-only allowlist; pausing for Node 0 review.",
            sensitive_hits=sensitive_hits,
            affects_others=affects_others,
        )

    def _build_eval(
        self,
        decision: str,
        risk: str,
        rule_id: str,
        action: str,
        tool: str,
        reason_zh: str,
        reason_en: str,
        sensitive_hits: list[str],
        affects_others: bool,
    ) -> GuardEvaluation:
        self_view = (
            f"工具 `{tool}` 請求執行：`{action}`。"
            f"此閘道僅在應用層檢核規則，不取代作業系統權限隔離。"
        )
        if affects_others or decision in ("ASK", "DENY"):
            partner_view = (
                "需要 0 號節點（人類清明主權）決定是否放行；"
                "若涉及他人資料或公開發布，請先確認對象同意。"
            )
        else:
            partner_view = "唯讀本機查詢，不改變他人或使用者資料。"

        if decision == "DENY":
            env_view = "高風險不可逆或外洩風險，已直接攔截，未對環境造成任何改動。"
        elif decision == "ASK":
            env_view = (
                f"工作目錄 `{self.workspace}` 或外部狀態可能發生變化；"
                "建議執行前先建立 `node0 snapshot` 以便一鍵回滾。"
            )
        else:
            env_view = f"僅於 `{self.workspace}` 執行唯讀檢視，無外部副作用。"

        return GuardEvaluation(
            decision=decision,
            risk=risk,
            rule_id=rule_id,
            action=action,
            tool=tool,
            reason_zh=reason_zh,
            reason_en=reason_en,
            tri_transparent={
                "self": self_view,
                "partner": partner_view,
                "environment": env_view,
            },
            sensitive_hits=sensitive_hits,
        )

    def _last_hash(self) -> str:
        if not self.audit_file.is_file():
            return "GENESIS"
        last_line = ""
        with self.audit_file.open("r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    last_line = line.strip()
        if not last_line:
            return "GENESIS"
        return json.loads(last_line).get("entry_hash", "GENESIS")

    @staticmethod
    def _compute_hash(payload: dict[str, Any]) -> str:
        canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def record_audit(
        self,
        evaluation: GuardEvaluation,
        outcome: str,
        node0_approved: bool | None = None,
        exit_code: int | None = None,
        note: str = "",
    ) -> dict[str, Any]:
        """Append a hash-chained audit entry to .node0/audit.jsonl."""
        self.audit_dir.mkdir(parents=True, exist_ok=True)
        prev_hash = self._last_hash()
        payload: dict[str, Any] = {
            "timestamp": _utc_now(),
            "prev_hash": prev_hash,
            "decision": evaluation.decision,
            "risk": evaluation.risk,
            "rule_id": evaluation.rule_id,
            "tool": evaluation.tool,
            "action": evaluation.action,
            "outcome": outcome,
            "node0_approved": node0_approved,
            "exit_code": exit_code,
            "note": note,
        }
        entry_hash = self._compute_hash(payload)
        entry = {**payload, "entry_hash": entry_hash}
        with self.audit_file.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return entry

    def read_audit_log(self, limit: int = 100) -> list[dict[str, Any]]:
        if not self.audit_file.is_file():
            return []
        entries: list[dict[str, Any]] = []
        with self.audit_file.open("r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    entries.append(json.loads(line))
        return entries[-limit:]

    def verify_audit_log(self) -> dict[str, Any]:
        """Verify SHA-256 hash chain integrity across all audit entries."""
        if not self.audit_file.is_file():
            return {"valid": True, "entries": 0, "message": "尚無審計紀錄（空日誌）"}

        expected_prev = "GENESIS"
        count = 0
        with self.audit_file.open("r", encoding="utf-8") as fh:
            for idx, raw in enumerate(fh, start=1):
                if not raw.strip():
                    continue
                entry = json.loads(raw)
                stored_hash = entry.get("entry_hash")
                if entry.get("prev_hash") != expected_prev:
                    return {
                        "valid": False,
                        "entries": count,
                        "failed_line": idx,
                        "message": f"第 {idx} 筆紀錄雜湊鏈斷裂（prev_hash 不符）",
                    }
                payload = {k: v for k, v in entry.items() if k != "entry_hash"}
                recomputed = self._compute_hash(payload)
                if stored_hash != recomputed:
                    return {
                        "valid": False,
                        "entries": count,
                        "failed_line": idx,
                        "message": f"第 {idx} 筆紀錄內容疑遭竄改（entry_hash 不符）",
                    }
                expected_prev = stored_hash
                count += 1

        return {
            "valid": True,
            "entries": count,
            "last_hash": expected_prev,
            "message": f"雜湊鏈完整，共驗證 {count} 筆紀錄。",
        }

    def format_tri_transparent_card(self, evaluation: GuardEvaluation) -> str:
        """Render a calm, readable Tri-Transparent approval card for terminal display."""
        border = "=" * 64
        lines = [
            border,
            f"  [Node 0 Guard · 三重透明簽核卡]  判定: {evaluation.decision}  |  風險: {evaluation.risk}",
            border,
            f"  規則編號 : {evaluation.rule_id}",
            f"  說明     : {evaluation.reason_zh}",
            "-" * 64,
            f"  Self        : {evaluation.tri_transparent['self']}",
            f"  Partner     : {evaluation.tri_transparent['partner']}",
            f"  Environment : {evaluation.tri_transparent['environment']}",
            border,
        ]
        return "\n".join(lines)

    def run_guarded_command(
        self,
        command: str,
        auto_approve: bool = False,
        dry_run: bool = False,
        prompt_fn: Any = None,
    ) -> dict[str, Any]:
        """Evaluate, optionally ask Node 0, execute command, and log the result."""
        evaluation = self.evaluate(command, tool="shell")

        if evaluation.decision == "DENY":
            entry = self.record_audit(
                evaluation,
                outcome="BLOCKED",
                node0_approved=False,
                note="Hard policy block",
            )
            return {
                "executed": False,
                "evaluation": evaluation.to_dict(),
                "audit": entry,
            }

        approved = True
        if evaluation.decision == "ASK":
            if dry_run:
                entry = self.record_audit(
                    evaluation,
                    outcome="DRY_RUN_PAUSED",
                    node0_approved=None,
                    note="Paused in dry-run mode",
                )
                return {
                    "executed": False,
                    "evaluation": evaluation.to_dict(),
                    "audit": entry,
                }
            if not auto_approve:
                asker = prompt_fn or input
                answer = str(asker("0 號節點確認執行此操作？ [y/N]: ")).strip().lower()
                approved = answer in ("y", "yes")
            if not approved:
                entry = self.record_audit(
                    evaluation,
                    outcome="REJECTED_BY_NODE0",
                    node0_approved=False,
                    note="Node 0 declined execution",
                )
                return {
                    "executed": False,
                    "evaluation": evaluation.to_dict(),
                    "audit": entry,
                }

        if dry_run:
            entry = self.record_audit(
                evaluation,
                outcome="DRY_RUN_ALLOWED",
                node0_approved=approved,
                note="Dry-run mode; command not executed",
            )
            return {
                "executed": False,
                "evaluation": evaluation.to_dict(),
                "audit": entry,
            }

        completed = subprocess.run(
            command,
            shell=True,
            cwd=str(self.workspace),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        entry = self.record_audit(
            evaluation,
            outcome="EXECUTED",
            node0_approved=approved,
            exit_code=completed.returncode,
        )
        return {
            "executed": True,
            "returncode": completed.returncode,
            "stdout": completed.stdout,
            "stderr": completed.stderr,
            "evaluation": evaluation.to_dict(),
            "audit": entry,
        }
